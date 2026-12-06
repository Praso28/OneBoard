"""End-to-end lifecycle through the HTTP API with a scripted LLM."""

from conftest import wait_for

from config import settings


def _make_project(client):
    p = client.post("/projects/", json={"name": "Todo", "description": "Build a todo app"}).json()
    return p["id"]


def _ratify(client, pid, milestones_plan=None):
    body = {
        "project_id": pid,
        "objective": "Todo app",
        "scope": "CRUD",
        "out_of_scope": "Auth",
        "milestones_plan": milestones_plan or [],
    }
    c = client.post("/constitutions/", json=body).json()
    r = client.post(f"/constitutions/{c['id']}/approve")
    assert r.status_code == 200
    return c["id"]


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"
    assert "default" in client.get("/roles").json()


def test_discovery_asks_then_reports_and_persists_history(client):
    pid = _make_project(client)
    first = client.post(f"/projects/{pid}/discovery", json={"message": "Build a todo app"}).json()
    assert first["action"] == "ask_questions"
    second = client.post(f"/projects/{pid}/discovery", json={"message": "Just me"}).json()
    assert second["action"] == "generate_report"
    history = client.get(f"/projects/{pid}").json()["discovery_history"]
    assert [h["role"] for h in history] == ["board", "system", "board", "system"]


def test_plan_requires_approved_constitution(client):
    pid = _make_project(client)
    client.post("/constitutions/", json={"project_id": pid, "objective": "o", "scope": "s", "out_of_scope": "x"})
    assert client.post(f"/projects/{pid}/plan").status_code == 400


def test_full_lifecycle_with_approval_gates(client, fake_llm):
    pid = _make_project(client)
    _ratify(client, pid)

    plan = client.post(f"/projects/{pid}/plan").json()
    assert plan["tasks_count"] == 2
    mid = plan["milestone_id"]

    def tasks():
        return client.get(f"/milestones/{mid}/tasks").json()

    assert wait_for(lambda: all(t["status"] == "completed" for t in tasks()))
    workspace = settings.workspaces_dir / f"project_{pid}"
    assert (workspace / "app.py").read_text() == "print('hello')\n"
    assert (workspace / "README.md").exists()

    # Roles are configurable: each worker prompt carries its role's standing instructions.
    worker_prompts = [c["system"] for c in fake_llm.calls if "autonomous coding agent" in c["system"]]
    assert any("Validate inputs at API boundaries" in s for s in worker_prompts)

    # Approving every artifact completes the milestone and drafts the next one, which waits for the board.
    for t in tasks():
        r = client.post(f"/artifacts/{t['output_artifact_id']}/review", json={"status": "approved"})
        assert r.status_code == 200
    milestones = client.get(f"/projects/{pid}/milestones").json()
    assert [m["status"] for m in milestones] == ["completed", "draft"]
    draft = milestones[1]
    draft_tasks = client.get(f"/milestones/{draft['id']}/tasks").json()
    assert draft_tasks and all(t["status"] == "draft" for t in draft_tasks)

    # Ad-hoc tasks can't be pushed into a milestone the board hasn't approved.
    r = client.post("/tasks/", json={"milestone_id": draft["id"], "assigned_agent": "x", "instruction": "y"})
    assert r.status_code == 409

    client.post(f"/milestones/{draft['id']}/approve")
    assert wait_for(
        lambda: all(t["status"] == "completed" for t in client.get(f"/milestones/{draft['id']}/tasks").json())
    )
    assert (workspace / "index.html").exists()

    export = client.get(f"/projects/{pid}/export")
    assert export.status_code == 200 and export.content[:2] == b"PK"


def test_rejection_dispatches_fix_task(client):
    pid = _make_project(client)
    _ratify(client, pid)
    mid = client.post(f"/projects/{pid}/plan").json()["milestone_id"]
    assert wait_for(lambda: all(t["status"] == "completed" for t in client.get(f"/milestones/{mid}/tasks").json()))
    art = client.get(f"/milestones/{mid}/tasks").json()[0]["output_artifact_id"]
    r = client.post(f"/artifacts/{art}/review", json={"status": "rejected", "comments": "add logging"}).json()
    assert "new_task_id" in r
    assert client.post(f"/artifacts/{art}/review", json={"status": "maybe"}).status_code == 422


def test_worker_refuses_path_traversal(client, fake_llm):
    pid = _make_project(client)
    _ratify(client, pid)
    evil = {"file_path": "../../pwned.py", "code": "x=1", "notes": ""}
    fake_llm.worker_replies = [evil, evil, evil]
    mid = client.post(f"/projects/{pid}/plan").json()["milestone_id"]
    assert wait_for(
        lambda: all(t["status"] in ("completed", "failed") for t in client.get(f"/milestones/{mid}/tasks").json())
    )
    first = client.get(f"/milestones/{mid}/tasks").json()[0]
    assert first["status"] == "failed"
    assert "escapes the workspace" in first["notes"]
    assert not (settings.workspaces_dir.parent / "pwned.py").exists()


def test_worker_retries_after_syntax_error(client, fake_llm):
    pid = _make_project(client)
    _ratify(client, pid)
    fake_llm.worker_replies = [
        {"file_path": "app.py", "code": "def (:", "notes": ""},
        {"file_path": "app.py", "code": "x = 1\n", "notes": "fixed"},
    ]
    mid = client.post(f"/projects/{pid}/plan").json()["milestone_id"]
    assert wait_for(lambda: all(t["status"] == "completed" for t in client.get(f"/milestones/{mid}/tasks").json()))
    retry_prompts = [c["user"] for c in fake_llm.calls if "was rejected" in c["user"]]
    assert retry_prompts and "app.py" in retry_prompts[0]


def test_constitution_milestone_plan_creates_gated_milestones(client):
    pid = _make_project(client)
    _ratify(client, pid, [{"title": "A"}, {"title": "B"}])
    ms = client.get(f"/projects/{pid}/milestones").json()
    assert [(m["title"], m["status"]) for m in ms] == [("A", "active"), ("B", "draft")]
    assert client.get(f"/projects/{pid}").json()["current_milestone_id"] == ms[0]["id"]


def test_missing_resources_404(client):
    assert client.get("/projects/9999").status_code == 404
    assert client.post("/milestones/9999/approve").status_code == 404
    assert client.get("/artifacts/9999").status_code == 404
