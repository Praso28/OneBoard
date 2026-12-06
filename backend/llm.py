"""LLM access layer.

`OllamaLLM` talks to a local Ollama server. `ReplayLLM` serves responses from a
JSONL recording so the whole pipeline can run offline (tests, CI, the demo).
Agents always go through `get_llm()` so the provider can be swapped at runtime.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from pathlib import Path
from typing import Any, Protocol

from config import settings

log = logging.getLogger("oneboard.llm")


class LLM(Protocol):
    def query_json(self, system_prompt: str, user_prompt: str, model: str | None = None) -> dict[str, Any]: ...

    def query_text(self, system_prompt: str, user_prompt: str, model: str | None = None) -> str: ...


def parse_json(content: str) -> dict[str, Any]:
    """Parse a JSON object out of a model reply.

    Handles bare JSON, JSON in markdown fences, JSON surrounded by prose, and as a
    last resort pulls `file_path` / `code` / `notes` out of almost-JSON.
    Raises ValueError when nothing usable is found.
    """
    try:
        value = json.loads(content)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass

    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", content)
    if match:
        try:
            value = json.loads(match.group(1).strip())
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            pass

    start, end = content.find("{"), content.rfind("}")
    if start != -1 and end > start:
        try:
            value = json.loads(content[start : end + 1])
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            pass

    fp_m = re.search(r'"file_path"\s*:\s*"([^"]+)"', content)
    code_m = re.search(r'"code"\s*:\s*"([\s\S]*?)"\s*,\s*"notes"', content) or re.search(
        r'"code"\s*:\s*"([\s\S]*?)"\s*(?:\}\s*$|\}\s*```|$)', content
    )
    if fp_m and code_m:
        notes_m = re.search(r'"notes"\s*:\s*"([\s\S]*?)"\s*(?:\}\s*$|\}\s*```|$)', content)

        def unescape(s: str) -> str:
            return s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")

        return {
            "file_path": fp_m.group(1),
            "code": unescape(code_m.group(1)),
            "notes": unescape(notes_m.group(1)) if notes_m else "Parsed via fallback extraction.",
        }

    raise ValueError("model reply did not contain a JSON object")


class _Recorder:
    def __init__(self, path: str | None):
        self.path = Path(path) if path else None
        self.lock = threading.Lock()

    def write(self, **entry: Any) -> None:
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        entry["ts"] = time.time()
        with self.lock, self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


class OllamaLLM:
    def __init__(self, host: str | None = None, model: str | None = None, record_path: str | None = None):
        self.host = host or settings.ollama_host
        self.model = model or settings.ollama_model
        self._client = None
        self.recorder = _Recorder(record_path if record_path is not None else settings.llm_record_path)

    @property
    def client(self):
        if self._client is None:
            import ollama  # imported lazily so tests and replay mode don't need a server

            self._client = ollama.Client(host=self.host)
        return self._client

    def _chat(self, system_prompt: str, user_prompt: str, model: str | None) -> str:
        model = model or self.model
        response = self.client.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            options={"num_ctx": settings.ollama_num_ctx, "num_predict": settings.ollama_num_predict},
        )
        try:
            content = response.message.content or ""
        except AttributeError:
            content = response.get("message", {}).get("content", "")
        self.recorder.write(model=model, system=system_prompt, user=user_prompt, response=content)
        return content

    def query_json(self, system_prompt: str, user_prompt: str, model: str | None = None) -> dict[str, Any]:
        content = ""
        try:
            content = self._chat(system_prompt, user_prompt, model)
            return parse_json(content)
        except Exception as exc:  # network errors, missing model, unparseable output
            log.warning("LLM JSON query failed: %s; raw=%r", exc, content[:500])
            return {"error": str(exc), "status": "failed"}

    def query_text(self, system_prompt: str, user_prompt: str, model: str | None = None) -> str:
        try:
            return self._chat(system_prompt, user_prompt, model)
        except Exception as exc:
            log.warning("LLM text query failed: %s", exc)
            return f"Error: {exc}"


class ReplayLLM:
    """Returns recorded responses in order. Raises when the recording runs out."""

    def __init__(self, responses: list[str]):
        self._responses = list(responses)
        self._lock = threading.Lock()
        self.calls: list[dict[str, Any]] = []

    @classmethod
    def from_file(cls, path: str | Path) -> ReplayLLM:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        return cls([json.loads(line)["response"] for line in lines if line.strip()])

    def _next(self, system_prompt: str, user_prompt: str, model: str | None) -> str:
        with self._lock:
            self.calls.append({"system": system_prompt, "user": user_prompt, "model": model})
            if not self._responses:
                raise RuntimeError("replay recording exhausted")
            return self._responses.pop(0)

    def query_json(self, system_prompt: str, user_prompt: str, model: str | None = None) -> dict[str, Any]:
        try:
            return parse_json(self._next(system_prompt, user_prompt, model))
        except Exception as exc:
            return {"error": str(exc), "status": "failed"}

    def query_text(self, system_prompt: str, user_prompt: str, model: str | None = None) -> str:
        return self._next(system_prompt, user_prompt, model)


_llm: LLM | None = None


def get_llm() -> LLM:
    global _llm
    if _llm is None:
        _llm = ReplayLLM.from_file(settings.llm_replay_path) if settings.llm_replay_path else OllamaLLM()
    return _llm


def set_llm(llm: LLM | None) -> None:
    """Swap the provider (used by tests and the demo recorder)."""
    global _llm
    _llm = llm
