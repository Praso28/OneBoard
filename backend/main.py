"""OneBoard API: board-governed, milestone-driven multi-agent runtime."""

import asyncio
import logging
import shutil
import tempfile
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from starlette.background import BackgroundTask

import models
import orchestrator
import schemas
from agents.discovery import DiscoveryAgent
from agents.planner import PlannerAgent
from config import settings
from database import engine, get_db
from models import utcnow
from orchestrator import dispatch_task
from roles import list_roles

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("oneboard.api")

models.Base.metadata.create_all(bind=engine)

discovery_agent = DiscoveryAgent()
planner_agent = PlannerAgent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.workspaces_dir.mkdir(parents=True, exist_ok=True)
    worker = asyncio.create_task(orchestrator.background_worker())
    await asyncio.sleep(0)  # let the worker create its queue before requests arrive
    yield
    worker.cancel()
    with suppress(asyncio.CancelledError):
        await worker


app = FastAPI(title="OneBoard API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_or_404(db: Session, model, obj_id: int, label: str):
    obj = db.get(model, obj_id)
    if obj is None:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    return obj


def _clean_tasks(raw) -> list[dict]:
    """Keep only well-formed task dicts from planner output."""
    if not isinstance(raw, list):
        return []
    return [t for t in raw if isinstance(t, dict) and str(t.get("instruction", "")).strip()]


# --- Health ---
@app.get("/")
def read_root():
    return {"status": "ok", "message": "OneBoard Autonomous Project Runtime is running"}


@app.get("/health")
def health():
    return {"status": "ok", "model": settings.ollama_model, "queued_tasks": orchestrator.pending()}


@app.get("/roles")
def get_roles():
    return list_roles()


# --- Projects ---
@app.post("/projects/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    db_project = models.Project(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@app.get("/projects/", response_model=list[schemas.Project])
def get_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Project).offset(skip).limit(min(limit, 500)).all()


@app.get("/projects/{project_id}", response_model=schemas.Project)
def get_project(project_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, models.Project, project_id, "Project")


@app.get("/projects/{project_id}/dashboard")
def get_dashboard_data(project_id: int, db: Session = Depends(get_db)):
    db_project = _get_or_404(db, models.Project, project_id, "Project")
    constitution = (
        db.query(models.Constitution)
        .filter(models.Constitution.project_id == project_id, models.Constitution.status == "approved")
        .order_by(models.Constitution.id.desc())
        .first()
    )
    milestones = db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()
    tasks = []
    if db_project.current_milestone_id:
        tasks = db.query(models.Task).filter(models.Task.milestone_id == db_project.current_milestone_id).all()
    return {
        "project": schemas.Project.model_validate(db_project),
        "constitution": schemas.Constitution.model_validate(constitution) if constitution else None,
        "milestones": [schemas.Milestone.model_validate(m) for m in milestones],
        "active_tasks": [schemas.TaskModel.model_validate(t) for t in tasks],
    }


@app.get("/projects/{project_id}/export")
def export_project(project_id: int, db: Session = Depends(get_db)):
    _get_or_404(db, models.Project, project_id, "Project")
    workspace_dir = settings.workspaces_dir / f"project_{project_id}"
    if not workspace_dir.is_dir():
        raise HTTPException(status_code=404, detail="Workspace not found")
    tmp = Path(tempfile.mkdtemp(prefix="oneboard-export-"))
    archive = shutil.make_archive(str(tmp / f"project_{project_id}"), "zip", workspace_dir)
    return FileResponse(
        path=archive,
        filename=f"oneboard_project_{project_id}.zip",
        media_type="application/zip",
        background=BackgroundTask(shutil.rmtree, tmp, ignore_errors=True),
    )


@app.post("/projects/{project_id}/discovery")
def project_discovery(project_id: int, payload: schemas.DiscoveryInput, db: Session = Depends(get_db)):
    db_project = _get_or_404(db, models.Project, project_id, "Project")
    history = list(db_project.discovery_history or [])
    history.append({"role": "board", "content": payload.message})
    response = discovery_agent.process_intent(db_project.description or db_project.name, history)
    history.append({"role": "system", "content": response.get("message") or "Processing..."})
    db_project.discovery_history = history
    db.commit()
    return response


# --- Constitutions (approval checkpoint 1) ---
@app.post("/constitutions/", response_model=schemas.Constitution)
def create_constitution(constitution: schemas.ConstitutionCreate, db: Session = Depends(get_db)):
    _get_or_404(db, models.Project, constitution.project_id, "Project")
    db_constitution = models.Constitution(**constitution.model_dump())
    db.add(db_constitution)
    db.commit()
    db.refresh(db_constitution)
    return db_constitution


@app.post("/constitutions/{constitution_id}/approve", response_model=schemas.Constitution)
def approve_constitution(constitution_id: int, db: Session = Depends(get_db)):
    db_constitution = _get_or_404(db, models.Constitution, constitution_id, "Constitution")
    if db_constitution.status == "approved":
        raise HTTPException(status_code=400, detail="Already approved")

    db_constitution.status = "approved"
    db_constitution.approved_at = utcnow()
    db_constitution.approved_by = "board"

    db_project = db.get(models.Project, db_constitution.project_id)
    db_project.status = "approved"
    created = []
    for index, m_plan in enumerate(db_constitution.milestones_plan or []):
        if not isinstance(m_plan, dict):
            continue
        milestone = models.Milestone(
            project_id=db_project.id,
            constitution_id=db_constitution.id,
            title=m_plan.get("title", f"Milestone {index + 1}"),
            description=m_plan.get("description", "Auto-generated milestone."),
            completion_criteria=m_plan.get("completion_criteria", ""),
            status="active" if not created else "draft",
        )
        db.add(milestone)
        created.append(milestone)
    db.flush()
    if created:
        db_project.current_milestone_id = created[0].id
    db.commit()
    db.refresh(db_constitution)
    return db_constitution


# --- Milestones (approval checkpoint 2) ---
@app.post("/milestones/", response_model=schemas.Milestone)
def create_milestone(milestone: schemas.MilestoneCreate, db: Session = Depends(get_db)):
    db_milestone = models.Milestone(**milestone.model_dump())
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    return db_milestone


@app.get("/projects/{project_id}/milestones", response_model=list[schemas.Milestone])
def get_project_milestones(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()


@app.post("/milestones/{milestone_id}/approve", response_model=schemas.Milestone)
def approve_milestone(milestone_id: int, db: Session = Depends(get_db)):
    milestone = _get_or_404(db, models.Milestone, milestone_id, "Milestone")
    if milestone.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft milestones can be approved")

    project = db.get(models.Project, milestone.project_id)
    milestone.status = "active"
    project.current_milestone_id = milestone.id
    project.status = "executing"

    tasks = db.query(models.Task).filter(models.Task.milestone_id == milestone.id).all()
    if not tasks:
        constitution = db.get(models.Constitution, milestone.constitution_id)
        if constitution:
            plan = planner_agent.generate_tasks_for_milestone(project, constitution, milestone)
            for t in _clean_tasks(plan.get("tasks")):
                db.add(
                    models.Task(
                        milestone_id=milestone.id,
                        assigned_agent=t.get("assigned_agent", "Software Engineer"),
                        instruction=t["instruction"],
                        status="pending",
                    )
                )
            db.flush()
            tasks = db.query(models.Task).filter(models.Task.milestone_id == milestone.id).all()

    to_dispatch = []
    for task in tasks:
        if task.status in ("draft", "pending"):
            task.status = "pending"
            to_dispatch.append(task.id)
    db.commit()
    for task_id in to_dispatch:
        dispatch_task(task_id)
    db.refresh(milestone)
    return milestone


# --- Tasks ---
@app.post("/tasks/", response_model=schemas.TaskModel)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    milestone = _get_or_404(db, models.Milestone, task.milestone_id, "Milestone")
    if milestone.status != "active":
        raise HTTPException(status_code=409, detail="Tasks can only be added to an approved, active milestone")
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    dispatch_task(db_task.id)
    return db_task


@app.get("/milestones/{milestone_id}/tasks", response_model=list[schemas.TaskModel])
def get_milestone_tasks(milestone_id: int, db: Session = Depends(get_db)):
    return db.query(models.Task).filter(models.Task.milestone_id == milestone_id).all()


@app.post("/projects/{project_id}/plan")
def generate_project_plan(project_id: int, db: Session = Depends(get_db)):
    db_project = _get_or_404(db, models.Project, project_id, "Project")
    constitution = (
        db.query(models.Constitution)
        .filter(models.Constitution.project_id == project_id)
        .order_by(models.Constitution.id.desc())
        .first()
    )
    if not constitution or constitution.status != "approved":
        raise HTTPException(status_code=400, detail="Project does not have an approved constitution")

    plan = planner_agent.generate_plan(db_project, constitution)
    m = plan.get("milestone") if isinstance(plan.get("milestone"), dict) else {}
    db_milestone = models.Milestone(
        project_id=project_id,
        constitution_id=constitution.id,
        title=m.get("title", "Phase 1"),
        description=m.get("description", ""),
        completion_criteria=m.get("completion_criteria", ""),
        status="active",
    )
    db.add(db_milestone)
    db.flush()
    db_project.current_milestone_id = db_milestone.id
    db_project.status = "executing"

    created = []
    for t in _clean_tasks(plan.get("tasks")):
        db_task = models.Task(
            milestone_id=db_milestone.id,
            assigned_agent=t.get("assigned_agent", "Generalist"),
            instruction=t["instruction"],
            status="pending",
        )
        db.add(db_task)
        created.append(db_task)
    db.commit()
    for db_task in created:
        dispatch_task(db_task.id)
    return {"message": "Plan generated successfully", "milestone_id": db_milestone.id, "tasks_count": len(created)}


# --- Artifacts (approval checkpoint 3) ---
@app.get("/artifacts/{artifact_id}", response_model=schemas.Artifact)
def get_artifact(artifact_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, models.Artifact, artifact_id, "Artifact")


@app.post("/artifacts/{artifact_id}/review")
def review_artifact(artifact_id: int, review: schemas.ReviewInput, db: Session = Depends(get_db)):
    artifact = _get_or_404(db, models.Artifact, artifact_id, "Artifact")
    artifact.review_status = review.status
    db.commit()

    if review.status == "rejected":
        original = db.query(models.Task).filter(models.Task.output_artifact_id == artifact_id).first()
        db_task = models.Task(
            milestone_id=artifact.milestone_id,
            assigned_agent=original.assigned_agent if original else "Backend Developer",
            instruction=(
                f"Update the file '{artifact.path_or_uri}'. Feedback from the board: {review.comments or 'none given'}"
            ),
            status="pending",
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        dispatch_task(db_task.id)
        return {"message": "Artifact rejected, new task dispatched.", "new_task_id": db_task.id}

    unfinished = (
        db.query(models.Task)
        .filter(
            models.Task.milestone_id == artifact.milestone_id,
            models.Task.status.notin_(("completed", "failed")),
        )
        .count()
    )
    pending_review = (
        db.query(models.Artifact)
        .filter(models.Artifact.milestone_id == artifact.milestone_id, models.Artifact.review_status == "pending")
        .count()
    )
    if unfinished or pending_review:
        return {"message": "Artifact approved."}

    milestone = db.get(models.Milestone, artifact.milestone_id) if artifact.milestone_id else None
    if milestone is None or milestone.status == "completed":
        return {"message": "Artifact approved."}

    milestone.status = "completed"
    milestone.completed_at = utcnow()
    db.commit()

    project = db.get(models.Project, milestone.project_id)
    constitution = db.get(models.Constitution, milestone.constitution_id)
    if constitution is None:
        return {"message": "Artifact approved. Milestone completed."}

    completed = (
        db.query(models.Milestone)
        .filter(models.Milestone.project_id == project.id, models.Milestone.status == "completed")
        .all()
    )
    plan = planner_agent.generate_next_milestone(project, constitution, completed)
    m = plan.get("milestone") if isinstance(plan.get("milestone"), dict) else {}
    next_milestone = models.Milestone(
        project_id=project.id,
        constitution_id=constitution.id,
        title=m.get("title", f"Phase {len(completed) + 1}"),
        description=m.get("description", ""),
        completion_criteria=m.get("completion_criteria", ""),
        status="draft",  # waits for the board before any agent runs
    )
    db.add(next_milestone)
    db.flush()
    for t in _clean_tasks(plan.get("tasks")):
        db.add(
            models.Task(
                milestone_id=next_milestone.id,
                assigned_agent=t.get("assigned_agent", "Generalist"),
                instruction=t["instruction"],
                status="draft",
            )
        )
    db.commit()
    return {"message": "Artifact approved. Milestone completed. New draft milestone generated."}


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
