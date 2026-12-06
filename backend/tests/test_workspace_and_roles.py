from pathlib import Path

import pytest

from agents.worker import check_role_policy, validate_file
from roles import get_role
from workspace import UnsafePathError, safe_join, snapshot


@pytest.mark.parametrize("bad", ["../escape.py", "/etc/passwd", "a/../../b.txt", "", "."])
def test_safe_join_blocks_escapes(tmp_path, bad):
    with pytest.raises(UnsafePathError):
        safe_join(tmp_path, bad)


def test_safe_join_allows_nested(tmp_path):
    assert safe_join(tmp_path, "src/app.py") == (tmp_path / "src" / "app.py").resolve()


def test_snapshot_skips_binaries_and_node_modules(tmp_path):
    (tmp_path / "a.py").write_text("x = 1")
    (tmp_path / "logo.png").write_bytes(b"\x89PNG")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "dep.js").write_text("//")
    assert [rel for rel, _ in snapshot(tmp_path)] == ["a.py"]


def test_validate_python_and_json(tmp_path):
    assert validate_file(Path("ok.py"), "x = 1\n") is None
    assert validate_file(Path("bad.py"), "def (:\n") is not None
    assert validate_file(Path("bad.json"), "{nope}") is not None


def test_roles_load_from_file_and_fall_back(tmp_path):
    cfg = tmp_path / "roles.json"
    cfg.write_text(
        '{"roles": {"default": {"instructions": "be brief"},'
        ' "Data Engineer": {"model": "qwen2.5-coder:7b", "allowed_extensions": [".py"]}}}'
    )
    de = get_role("data_engineer", cfg)
    assert de.model == "qwen2.5-coder:7b"
    assert de.allowed_extensions == [".py"]
    other = get_role("Astronaut", cfg)
    assert other.model is None and other.instructions == "be brief"


def test_role_policy():
    role = get_role("Frontend Developer")
    assert check_role_policy(role, "index.html") is None
    assert check_role_policy(role, "schema.sql") is not None
