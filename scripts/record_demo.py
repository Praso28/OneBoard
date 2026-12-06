"""Record a real end-to-end OneBoard run for the GitHub Pages demo.

Drives the API in-process against your local Ollama: discovery, constitution
approval, planning, task execution and artifact review. Every board action,
agent reply and generated file is written to docs/demo/run.json, which the
static demo page replays.

    OLLAMA_HOST=http://localhost:11434 OLLAMA_MODEL=qwen2.5-coder:7b \\
        python scripts/record_demo.py "Build a habit tracker web app"
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
tmp = tempfile.mkdtemp(prefix="oneboard-demo-")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{tmp}/demo.db")
os.environ.setdefault("WORKSPACES_DIR", f"{tmp}/workspaces")
os.environ.setdefault("LLM_RECORD_PATH", f"{tmp}/llm.jsonl")
sys.path.insert(0, str(ROOT / "backend"))

import main  # noqa: E402
from config import settings  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

DEFAULT_ANSWERS = [
    "Single user, runs locally in the browser. No login. Keep data in localStorage.",
    "Plain HTML, CSS and vanilla JavaScript so it opens without a build step.",
    "Success means I can add habits, tick them off daily and see a 7-day streak.",
]


class Recorder:
    def __init__(self):
        self.start = time.time()
        self.events: list[dict] = []

    def add(self, kind: str, **data):
        event = {"t": round(time.time() - self.start, 2), "kind": kind, **data}
        self.events.append(event)
        print(f"[{event['t']:7.1f}s] {kind}: {json.dumps(data)[:140]}")


def wait_tasks(client, milestone_id, timeout):
    deadline = time.time() + timeout
    while time.time() < deadline:
        tasks = client.get(f"/milestones/{milestone_id}/tasks").json()
        if tasks and all(t["status"] in ("completed", "failed") for t in tasks):
            return tasks
        time.sleep(1)
    raise TimeoutError("tasks did not finish in time")


def record(goal: str, answers: list[str], milestones: int, timeout: int) -> dict:
    rec = Recorder()
    with TestClient(main.app) as client:
        project = client.post(
            "/projects/", json={"name": goal[:60], "description": goal}
        ).json()
        pid = project["id"]
        rec.add("board_goal", text=goal)

        message, report = goal, None
        for round_no in range(4):
            if round_no:
                rec.add("board_message", text=message)
            reply = client.post(
                f"/projects/{pid}/discovery", json={"message": message}
            ).json()
            rec.add(
                "discovery_reply",
                action=reply.get("action"),
                message=reply.get("message"),
                questions=reply.get("questions", []),
                report=reply.get("report"),
            )
            if reply.get("action") == "generate_report" and reply.get("report"):
                report = reply["report"]
                break
            message = answers[min(round_no, len(answers) - 1)]
        if report is None:
            raise RuntimeError("discovery never produced a scope report")

        def as_list(v):
            return v if isinstance(v, list) else ([v] if v else [])

        constitution = client.post(
            "/constitutions/",
            json={
                "project_id": pid,
                "objective": str(report.get("objective", goal)),
                "scope": str(report.get("scope", "")),
                "out_of_scope": str(report.get("out_of_scope", "")),
                "assumptions": as_list(report.get("assumptions")),
                "constraints": as_list(report.get("constraints")),
                "risks": as_list(report.get("risks")),
            },
        ).json()
        rec.add("constitution_drafted", constitution=constitution)
        client.post(f"/constitutions/{constitution['id']}/approve")
        rec.add("board_approval", gate="constitution")

        plan = client.post(f"/projects/{pid}/plan").json()
        milestone_id = plan["milestone_id"]
        for n in range(milestones):
            milestone = next(
                m
                for m in client.get(f"/projects/{pid}/milestones").json()
                if m["id"] == milestone_id
            )
            tasks = client.get(f"/milestones/{milestone_id}/tasks").json()
            rec.add(
                "milestone_started",
                milestone=milestone,
                tasks=[
                    {
                        "id": t["id"],
                        "role": t["assigned_agent"],
                        "instruction": t["instruction"],
                    }
                    for t in tasks
                ],
            )
            for t in wait_tasks(client, milestone_id, timeout):
                artifact = (
                    client.get(f"/artifacts/{t['output_artifact_id']}").json()
                    if t["output_artifact_id"]
                    else None
                )
                rec.add(
                    "task_finished",
                    task_id=t["id"],
                    role=t["assigned_agent"],
                    status=t["status"],
                    notes=t["notes"],
                    file=artifact and artifact["path_or_uri"],
                    content=artifact and artifact["content"],
                )
                if artifact:
                    client.post(
                        f"/artifacts/{artifact['id']}/review",
                        json={"status": "approved"},
                    )
                    rec.add(
                        "board_review",
                        artifact=artifact["path_or_uri"],
                        status="approved",
                    )
            ms = client.get(f"/projects/{pid}/milestones").json()
            draft = next((m for m in ms if m["status"] == "draft"), None)
            if draft is None:
                break
            rec.add("next_milestone_drafted", milestone=draft)
            if n + 1 >= milestones:
                break
            client.post(f"/milestones/{draft['id']}/approve")
            rec.add("board_approval", gate="milestone", title=draft["title"])
            milestone_id = draft["id"]

    return {
        "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": settings.ollama_model,
        "goal": goal,
        "duration_s": round(time.time() - rec.start, 1),
        "events": rec.events,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("goal", nargs="?", default="Build a habit tracker web app")
    parser.add_argument(
        "--answer",
        action="append",
        help="Board answer to discovery questions (repeatable)",
    )
    parser.add_argument("--milestones", type=int, default=2)
    parser.add_argument(
        "--timeout", type=int, default=1800, help="Seconds to wait for each milestone"
    )
    parser.add_argument("--out", default=str(ROOT / "docs" / "demo" / "run.json"))
    args = parser.parse_args()
    run = record(
        args.goal, args.answer or DEFAULT_ANSWERS, args.milestones, args.timeout
    )
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(
        json.dumps(run, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\nWrote {args.out} ({len(run['events'])} events, {run['duration_s']}s)")
