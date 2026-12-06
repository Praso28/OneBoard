"""Worker agent: turns one task into one file in the project workspace."""

from __future__ import annotations

import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

import llm
import models
from database import SessionLocal
from models import utcnow
from roles import Role, get_role
from workspace import UnsafePathError, project_dir, safe_join, snapshot

log = logging.getLogger("oneboard.worker")

MAX_FIX_ATTEMPTS = 2


def validate_file(path: Path, content: str) -> str | None:
    """Cheap syntax checks so obviously broken files go back to the agent. Returns an error or None."""
    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            json.loads(content)
        except json.JSONDecodeError as exc:
            return str(exc)
    elif suffix == ".py":
        try:
            compile(content, str(path), "exec")
        except SyntaxError as exc:
            return f"{exc.msg} (line {exc.lineno})"
    elif suffix in (".js", ".mjs", ".cjs") and shutil.which("node"):
        result = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        if result.returncode != 0:
            return result.stderr.strip()[-2000:]
    return None


def check_role_policy(role: Role, relative_path: str) -> str | None:
    if not role.allowed_extensions:
        return None
    p = Path(relative_path)
    if p.suffix.lower() in role.allowed_extensions or p.name.lower() in role.allowed_extensions:
        return None
    return (
        f"The {role.name} role may only write files of these types: "
        f"{', '.join(role.allowed_extensions)}. '{relative_path}' is not allowed."
    )


class WorkerAgent:
    def __init__(self, agent_id: str, role: str):
        self.agent_id = agent_id
        self.role = get_role(role)

    def build_system_prompt(self, workspace: Path) -> str:
        files = snapshot(workspace)
        if files:
            context = "".join(f"--- {rel} ---\n{content}\n\n" for rel, content in files)
        else:
            context = "(Workspace is currently empty)\n"
        extra = f"\nStanding instructions for your role: {self.role.instructions}\n" if self.role.instructions else ""
        return f"""
            You are a specialized autonomous coding agent operating within the OneBoard Project Runtime.
            Your role is: {self.role.name}.{extra}
            You must output a structured JSON response containing the code you wrote and the file path where it should be saved.
            The file path must be relative to the project root and must stay inside it.

            Currently existing files and their contents in your workspace:
            {context}

            Expected JSON format:
            {{
                "file_path": "<relative path inside the workspace, e.g. index.html, server.py, or package.json>",
                "code": "<your complete, production-ready code>",
                "notes": "<any findings, blockers, or explanations>"
            }}
            """

    def process_task(self, task_id: int) -> None:
        db = SessionLocal()
        task = None
        try:
            task = db.get(models.Task, task_id)
            if not task:
                return
            task.status = "running"
            db.commit()
            log.info("[%s] task %s: %s", self.role.name, task_id, task.instruction[:200])

            project_id = task.milestone.project_id
            workspace = project_dir(project_id)
            system_prompt = self.build_system_prompt(workspace)
            client = llm.get_llm()

            prompt = task.instruction
            problem: str | None = None
            target: Path | None = None
            code = ""
            response: dict = {}
            for attempt in range(MAX_FIX_ATTEMPTS + 1):
                response = client.query_json(system_prompt, prompt, model=self.role.model)
                if "error" in response:
                    raise RuntimeError(f"LLM query failed: {response['error']}")

                code = response.get("code", response.get("content", ""))
                if not isinstance(code, str):
                    code = json.dumps(code, indent=2)
                relative = str(response.get("file_path") or f"output_task_{task_id}.txt")

                problem = check_role_policy(self.role, relative)
                if problem is None:
                    try:
                        target = safe_join(workspace, relative)
                    except UnsafePathError as exc:
                        problem = str(exc)
                if problem is None:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(code, encoding="utf-8")
                    problem = validate_file(target, code)
                    if problem is None:
                        break
                if attempt < MAX_FIX_ATTEMPTS:
                    log.info("[%s] task %s attempt %s rejected: %s", self.role.name, task_id, attempt + 1, problem)
                    prompt = (
                        f"{task.instruction}\n\nYour previous output for '{relative}' was rejected:\n{problem}\n"
                        "Fix the problem and return the corrected JSON."
                    )

            if target is None or not target.exists():
                raise RuntimeError(f"No file written: {problem}")

            notes = str(response.get("notes") or "Code generated successfully.")
            if problem:
                notes += f"\n\nWARNING: file saved with validation errors: {problem}"

            artifact = models.Artifact(
                project_id=project_id,
                milestone_id=task.milestone_id,
                owner=self.agent_id,
                type="code_file",
                path_or_uri=target.relative_to(workspace).as_posix(),
                content=code,
                review_status="pending",
            )
            db.add(artifact)
            db.commit()
            db.refresh(artifact)

            task.status = "completed"
            task.completed_at = utcnow()
            task.output_artifact_id = artifact.id
            task.notes = notes
            db.commit()
            log.info("[%s] task %s completed, artifact %s", self.role.name, task_id, artifact.id)
        except Exception as exc:
            log.exception("task %s failed", task_id)
            db.rollback()
            if task is not None:
                task.status = "failed"
                task.notes = f"Error: {exc}"
                db.commit()
        finally:
            db.close()


if __name__ == "__main__":  # pragma: no cover
    sys.exit("Run the API with `uvicorn main:app`; workers are started by the orchestrator.")
