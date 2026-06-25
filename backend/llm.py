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

class LLMProvider:
    def __init__(self, model: str = "gemma4:latest", host: str = "http://10.1.1.15:9000"):
        self.model = model
        self.client = ollama.Client(host=host)

    def _extract_content(self, response) -> str:
        """
        Safely extracts text content from an Ollama ChatResponse.
        Handles both old dict-style and new Pydantic-style responses.
        """
        try:
            # New Pydantic-style (ollama >= 0.2): response.message is a Message object
            return response.message.content or "{}"
        except AttributeError:
            pass
        try:
            # Old dict-style fallback
            return response.get('message', {}).get('content', '{}')
        except Exception:
            return "{}"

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

    def query_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        Queries the Ollama instance and attempts to parse the response as JSON.
        """
        content = "{}"
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                options={
                    "num_ctx": 16384,
                    "num_predict": 4096
                }
            )
            content = self._extract_content(response)
            safe_content_preview = content[:200].encode('ascii', errors='replace').decode('ascii')
            print(f"[LLM] Raw content: {safe_content_preview}")
            return self._parse_json(content)
        except Exception as e:
            safe_err = str(e).encode('ascii', errors='replace').decode('ascii')
            print(f"LLM Query Failed: {safe_err}")
            safe_content = content.encode('ascii', errors='replace').decode('ascii')
            print(f"Raw Content that failed to parse: {safe_content}")
            return {"error": str(e), "status": "failed"}

    def query_text(self, system_prompt: str, user_prompt: str) -> str:
        """
        Standard text query.
        """
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                options={
                    "num_ctx": 16384,
                    "num_predict": 4096
                }
            )
            return self._extract_content(response)
        except Exception as e:
            return f"Error: {str(e)}"

# Singleton instance
default_llm = LLMProvider(model="gemma4:latest", host="http://10.1.1.15:9000")
