"""Configurable agent roles.

Roles live in a JSON file (ROLES_FILE, default backend/roles.json). Each role can
pin its own Ollama model and add standing instructions to the worker prompt.
Unknown roles fall back to the "default" entry, so planners may invent new
roles without breaking execution.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from config import settings


@dataclass(frozen=True)
class Role:
    name: str
    model: str | None = None
    instructions: str = ""
    allowed_extensions: list[str] = field(default_factory=list)


def _normalise(name: str) -> str:
    return " ".join(name.lower().replace("_", " ").split())


@lru_cache(maxsize=4)
def _load(path: str) -> dict[str, dict]:
    file = Path(path)
    if not file.exists():
        return {}
    data = json.loads(file.read_text(encoding="utf-8"))
    return {_normalise(k): v for k, v in data.get("roles", {}).items()}


def get_role(name: str | None, path: Path | None = None) -> Role:
    roles = _load(str(path or settings.roles_file))
    key = _normalise(name or "default")
    spec = roles.get(key) or roles.get("default") or {}
    return Role(
        name=name or "Generalist",
        model=spec.get("model") or None,
        instructions=spec.get("instructions", ""),
        allowed_extensions=[e.lower() for e in spec.get("allowed_extensions", [])],
    )


def list_roles(path: Path | None = None) -> dict[str, dict]:
    return dict(_load(str(path or settings.roles_file)))
