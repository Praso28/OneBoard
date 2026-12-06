"""The demo recorder must produce a replayable run.json (run here against the scripted LLM)."""

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "record_demo.py"


def test_recorder_produces_replayable_run(fake_llm, tmp_path):
    spec = importlib.util.spec_from_file_location("record_demo", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    run = mod.record("Build a todo app", ["Just me"], milestones=2, timeout=10)
    kinds = [e["kind"] for e in run["events"]]
    assert kinds[0] == "board_goal"
    assert "constitution_drafted" in kinds and "board_approval" in kinds
    assert kinds.count("task_finished") >= 3
    assert any(e.get("file") == "app.py" and e.get("content") for e in run["events"])
    json.dumps(run)  # serialisable
