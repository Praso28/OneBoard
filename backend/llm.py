import sys
import io
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import ollama
import json
import re
from typing import Dict, Any, List
from config import OLLAMA_HOST, OLLAMA_MODEL

class LLMProvider:
    def __init__(self, model: str = OLLAMA_MODEL, host: str = OLLAMA_HOST):
        self.model = model
        self.client = ollama.Client(host=host)
        self.async_client = ollama.AsyncClient(host=host, timeout=300)

    def _extract_content(self, response) -> str:
        """
        Safely extracts text content from an Ollama ChatResponse.
        Handles both old dict-style and new Pydantic-style responses.
        """
        content = "{}"
        try:
            # New Pydantic-style (ollama >= 0.2): response.message is a Message object
            content = response.message.content or "{}"
        except AttributeError:
            try:
                # Old dict-style fallback
                content = response.get('message', {}).get('content', '{}')
            except Exception:
                pass
                
        # Remove <think>...</think> tags if they exist
        content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        return content

    def _parse_json(self, content: str) -> Dict[str, Any]:
        """
        Attempts to parse JSON from raw content.
        Falls back to regex extraction if wrapped in markdown fences.
        """
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # 1. Attempt to extract JSON block from markdown code fences
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', content)
            if match:
                try:
                    return json.loads(match.group(1).strip())
                except json.JSONDecodeError:
                    pass
            
            # 2. Fallback: Find first '{' and last '}'
            start = content.find('{')
            end = content.rfind('}')
            if start != -1 and end != -1 and end > start:
                try:
                    return json.loads(content[start:end+1])
                except json.JSONDecodeError:
                    pass
            
            # 3. Fallback: Direct regex extraction of fields
            try:
                fp_m = re.search(r'"file_path"\s*:\s*"([^"]+)"', content)
                notes_m = re.search(r'"notes"\s*:\s*"([\s\S]*?)"\s*(?:\}\s*$|\}\s*```|$)', content)
                # Code might be followed by notes or end of object
                code_m = re.search(r'"code"\s*:\s*"([\s\S]*?)"\s*,\s*"notes"', content) or re.search(r'"code"\s*:\s*"([\s\S]*?)"\s*(?:\}\s*$|\}\s*```|$)', content)
                
                if fp_m and code_m:
                    code_val = code_m.group(1)
                    # Unescape double quotes and backslashes
                    code_val = code_val.replace('\\"', '"').replace('\\\\', '\\')
                    notes_val = notes_m.group(1) if notes_m else "Parsed via regex fallback."
                    notes_val = notes_val.replace('\\"', '"').replace('\\\\', '\\')
                    return {
                        "file_path": fp_m.group(1),
                        "code": code_val,
                        "notes": notes_val
                    }
            except Exception as rex_err:
                print(f"Regex extraction fallback error: {rex_err}")
                
            raise

    def query_json(self, system_prompt: str, user_prompt: str):
        """
        Queries the Ollama instance and attempts to parse the response as JSON.
        Returns a tuple: (parsed_json_dict, usage_dict)
        """
        content = "{}"
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                format="json",
                options={
                    "num_ctx": 16384,
                    "num_predict": -1 if "deepseek" in self.model.lower() else 4096
                }
            )
            content = self._extract_content(response)
            
            # Extract token metrics if available
            try:
                # Support both dict and object notations
                if hasattr(response, "prompt_eval_count"):
                    usage["prompt_tokens"] = getattr(response, "prompt_eval_count", 0)
                    usage["completion_tokens"] = getattr(response, "eval_count", 0)
                elif isinstance(response, dict):
                    usage["prompt_tokens"] = response.get("prompt_eval_count", 0)
                    usage["completion_tokens"] = response.get("eval_count", 0)
                usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]
            except Exception:
                pass
                
            safe_content_preview = content[:200].encode('ascii', errors='replace').decode('ascii')
            print(f"[LLM] Raw content: {safe_content_preview}")
            return self._parse_json(content), usage
        except Exception as e:
            safe_err = str(e).encode('ascii', errors='replace').decode('ascii')
            print(f"LLM Query Failed: {safe_err}")
            safe_content = content.encode('ascii', errors='replace').decode('ascii')
            print(f"Raw Content that failed to parse: {safe_content}")
            return {"error": str(e), "status": "failed"}, usage

    async def query_json_streaming(self, system_prompt: str, user_prompt: str, heartbeat_callback=None):
        """
        Queries the Ollama instance asynchronously with streaming enabled.
        Calls heartbeat_callback (if provided) between chunks to keep the NATS message alive.
        Returns a tuple: (parsed_json_dict, usage_dict)
        """
        content = ""
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        try:
            stream = await self.async_client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                format="json",
                stream=True,
                options={
                    "num_ctx": 16384,
                    "num_predict": -1 if "deepseek" in self.model.lower() else 4096
                }
            )
            
            async for chunk in stream:
                if heartbeat_callback:
                    try:
                        await heartbeat_callback()
                    except Exception as h_err:
                        print(f"Heartbeat error: {h_err}")
                
                # Extract chunk text
                try:
                    chunk_text = chunk.message.content or ""
                    content += chunk_text
                except AttributeError:
                    try:
                        chunk_text = chunk.get('message', {}).get('content', '')
                        content += chunk_text
                    except Exception:
                        pass
                
                # Extract usage stats from the final chunk if present
                try:
                    if hasattr(chunk, "prompt_eval_count") and chunk.prompt_eval_count is not None:
                        usage["prompt_tokens"] = getattr(chunk, "prompt_eval_count", 0)
                        usage["completion_tokens"] = getattr(chunk, "eval_count", 0)
                    elif isinstance(chunk, dict) and "prompt_eval_count" in chunk:
                        usage["prompt_tokens"] = chunk.get("prompt_eval_count", 0)
                        usage["completion_tokens"] = chunk.get("eval_count", 0)
                except Exception:
                    pass

            usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]
            
            # Post-process full content
            content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
            
            safe_content_preview = content[:200].encode('ascii', errors='replace').decode('ascii')
            print(f"[LLM Async] Raw content: {safe_content_preview}")
            return self._parse_json(content), usage
        except Exception as e:
            safe_err = str(e).encode('ascii', errors='replace').decode('ascii')
            print(f"LLM Async Query Failed: {safe_err}")
            safe_content = content.encode('ascii', errors='replace').decode('ascii')
            print(f"Raw Content that failed to parse: {safe_content}")
            return {"error": str(e), "status": "failed"}, usage

    def query_text(self, system_prompt: str, user_prompt: str):
        """
        Standard text query.
        Returns a tuple: (text, usage_dict)
        """
        usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                options={
                    "num_ctx": 16384,
                    "num_predict": -1 if "deepseek" in self.model.lower() else 4096
                }
            )
            
            try:
                if hasattr(response, "prompt_eval_count"):
                    usage["prompt_tokens"] = getattr(response, "prompt_eval_count", 0)
                    usage["completion_tokens"] = getattr(response, "eval_count", 0)
                elif isinstance(response, dict):
                    usage["prompt_tokens"] = response.get("prompt_eval_count", 0)
                    usage["completion_tokens"] = response.get("eval_count", 0)
                usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]
            except Exception:
                pass
                
            return self._extract_content(response), usage
        except Exception as e:
            return f"Error: {str(e)}", usage

# Singleton instance
default_llm = LLMProvider(model=OLLAMA_MODEL, host=OLLAMA_HOST)
