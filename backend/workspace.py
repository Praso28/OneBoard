"""Filesystem helpers for per-project agent workspaces."""

from pathlib import Path

from config import settings

SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".zip", ".pdf", ".ico", ".woff", ".woff2"}
MAX_FILE_CHARS = 15_000


class UnsafePathError(ValueError):
    """Raised when an agent asks to write outside its project workspace."""


def project_dir(project_id: int) -> Path:
    path = settings.workspaces_dir / f"project_{project_id}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_join(root: Path, relative: str) -> Path:
    """Resolve `relative` inside `root`, refusing absolute paths and `..` escapes."""
    if not relative or not str(relative).strip():
        raise UnsafePathError("empty file path")
    candidate = Path(str(relative).strip())
    if candidate.is_absolute() or candidate.drive:
        raise UnsafePathError(f"absolute paths are not allowed: {relative}")
    root = root.resolve()
    target = (root / candidate).resolve()
    if target != root and root not in target.parents:
        raise UnsafePathError(f"path escapes the workspace: {relative}")
    if target == root:
        raise UnsafePathError("file path points at the workspace root")
    return target


def snapshot(root: Path) -> list[tuple[str, str]]:
    """Return (relative_path, content) for every readable text file in a workspace."""
    files: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts) or path.suffix.lower() in BINARY_SUFFIXES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if len(content) > MAX_FILE_CHARS:
            content = content[:MAX_FILE_CHARS] + "\n...[TRUNCATED]"
        files.append((rel.as_posix(), content))
    return files
