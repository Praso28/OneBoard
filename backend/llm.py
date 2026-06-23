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
            # Attempt to extract JSON block from markdown code fences
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', content)
            if match:
                return json.loads(match.group(1).strip())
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
                format="json"
            )
            content = self._extract_content(response)
            print(f"[LLM] Raw content: {content[:200]}")
            return self._parse_json(content)
        except Exception as e:
            print(f"LLM Query Failed: {e}")
            print(f"Raw Content that failed to parse: {content}")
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
                ]
            )
            return self._extract_content(response)
        except Exception as e:
            return f"Error: {str(e)}"

# Singleton instance
default_llm = LLMProvider(model="gemma4:latest", host="http://10.1.1.15:9000")
