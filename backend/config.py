"""Runtime configuration, read from environment variables.

Every setting has a local-first default so `uvicorn main:app` works on a
laptop with Ollama running on its default port.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
REPO_DIR = BACKEND_DIR.parent


def _split(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    ollama_host: str = field(default_factory=lambda: os.getenv("OLLAMA_HOST", "http://localhost:11434"))
    ollama_model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "gemma4:latest"))
    ollama_num_ctx: int = field(default_factory=lambda: int(os.getenv("OLLAMA_NUM_CTX", "16384")))
    ollama_num_predict: int = field(default_factory=lambda: int(os.getenv("OLLAMA_NUM_PREDICT", "4096")))
    database_url: str = field(
        default_factory=lambda: os.getenv("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'oneboard.db'}")
    )
    workspaces_dir: Path = field(
        default_factory=lambda: Path(os.getenv("WORKSPACES_DIR", str(REPO_DIR / "workspaces"))).resolve()
    )
    roles_file: Path = field(
        default_factory=lambda: Path(os.getenv("ROLES_FILE", str(BACKEND_DIR / "roles.json"))).resolve()
    )
    cors_origins: list[str] = field(
        default_factory=lambda: _split(os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"))
    )
    # Record every LLM exchange to this JSONL file (used to build the demo replay).
    llm_record_path: str | None = field(default_factory=lambda: os.getenv("LLM_RECORD_PATH") or None)
    # Serve LLM responses from a recorded JSONL file instead of Ollama (tests, offline demos).
    llm_replay_path: str | None = field(default_factory=lambda: os.getenv("LLM_REPLAY_PATH") or None)


settings = Settings()
