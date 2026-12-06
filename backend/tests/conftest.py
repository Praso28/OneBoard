import json
import os
import tempfile
import time

import pytest

# Configure an isolated database and workspace before any app module is imported.
_TMP = tempfile.mkdtemp(prefix="oneboard-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["WORKSPACES_DIR"] = f"{_TMP}/workspaces"
os.environ.pop("LLM_REPLAY_PATH", None)
os.environ.pop("LLM_RECORD_PATH", None)

import llm  # noqa: E402


class ScriptedLLM:
    """Deterministic stand-in for Ollama that answers by agent type."""

    def __init__(self):
        self.calls = []
        self.discovery_turns = 0
        self.worker_replies: list[dict] = []

    def query_json(self, system_prompt, user_prompt, model=None):
        self.calls.append({"system": system_prompt, "user": user_prompt, "model": model})
        if "Discovery Layer" in system_prompt:
            self.discovery_turns += 1
            if self.discovery_turns == 1:
                return {"action": "ask_questions", "questions": ["Who are the users?"], "message": "One question."}
            return {
                "action": "generate_report",
                "message": "Scope locked.",
                "report": {
                    "objective": "Todo app",
                    "scope": "CRUD todos",
                    "out_of_scope": "Auth",
                    "assumptions": [],
                    "constraints": ["Runs locally"],
                    "risks": [],
                },
            }
        if "NEXT logical execution Milestone" in system_prompt:
            return {
                "milestone": {"title": "Phase 2", "description": "Add UI", "completion_criteria": "UI renders"},
                "tasks": [{"instruction": "Create index.html", "assigned_agent": "Frontend Developer"}],
            }
        if '"tasks": [' in system_prompt and "milestone" not in user_prompt.lower():
            return {"tasks": [{"instruction": "Create app.py", "assigned_agent": "Backend Developer"}]}
        if "Lead Planner" in system_prompt:
            return {
                "milestone": {"title": "Phase 1", "description": "Scaffold", "completion_criteria": "Runs"},
                "tasks": [
                    {"instruction": "Create app.py", "assigned_agent": "Backend Developer"},
                    {"instruction": "Create README.md", "assigned_agent": "Technical Writer"},
                ],
            }
        if "autonomous coding agent" in system_prompt:
            if self.worker_replies:
                return self.worker_replies.pop(0)
            name = next((n for n in ("README.md", "index.html") if n in user_prompt), "app.py")
            return {"file_path": name, "code": "print('hello')\n", "notes": "done"}
        return {"error": "unexpected prompt"}

    def query_text(self, system_prompt, user_prompt, model=None):
        return json.dumps(self.query_json(system_prompt, user_prompt, model))


@pytest.fixture
def fake_llm():
    fake = ScriptedLLM()
    llm.set_llm(fake)
    yield fake
    llm.set_llm(None)


@pytest.fixture
def client(fake_llm):
    from fastapi.testclient import TestClient

    import main

    with TestClient(main.app) as c:
        yield c


def wait_for(predicate, timeout=5.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        time.sleep(0.05)
    return False
