import sys
import io
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict
import asyncio
import nats
import json
import logging

import models, schemas
import os
import shutil

from database import engine, get_db
from agents.orchestrator_agent import process_project

models.Base.metadata.create_all(bind=engine)

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    from database import SessionLocal, seed_default_configs
    db = SessionLocal()
    try:
        seed_default_configs(db)
    except Exception as e:
        print(f"Failed to seed default configs: {e}")
    finally:
        db.close()
    yield

app = FastAPI(title="OneBoard Production API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket Manager for Real-Time Streaming
class ConnectionManager:
    def __init__(self):
        # project_id -> list of active connections
        self.active_connections: Dict[int, List[WebSocket]] = {}
        self.nats_tasks: Dict[int, asyncio.Task] = {}

    async def connect(self, websocket: WebSocket, project_id: int):
        await websocket.accept()
        if project_id not in self.active_connections:
            self.active_connections[project_id] = []
            # Start a background task to listen to NATS for this project
            self.nats_tasks[project_id] = asyncio.create_task(self.listen_to_project_events(project_id))
        self.active_connections[project_id].append(websocket)

    def disconnect(self, websocket: WebSocket, project_id: int):
        if project_id in self.active_connections:
            self.active_connections[project_id].remove(websocket)
            if not self.active_connections[project_id]:
                # No more clients watching this project, cancel NATS listener
                self.nats_tasks[project_id].cancel()
                del self.nats_tasks[project_id]
                del self.active_connections[project_id]

    async def broadcast_to_project(self, project_id: int, message: str):
        if project_id in self.active_connections:
            for connection in self.active_connections[project_id]:
                try:
                    await connection.send_text(message)
                except Exception:
                    pass

    async def listen_to_project_events(self, project_id: int):
        import nats
        from config import NATS_URL
        nc = None
        try:
            nc = await nats.connect(NATS_URL)
            # Subscribe to agent events for this project
            sub = await nc.subscribe(f"project.{project_id}.events")
            
            while True:
                try:
                    msg = await sub.next_msg(timeout=5.0)
                    await self.broadcast_to_project(project_id, msg.data.decode())
                except nats.errors.TimeoutError:
                    continue
        except asyncio.CancelledError:
            if nc is not None:
                await nc.close()
        except Exception as e:
            print(f"WS NATS Listener Error: {e}")
            if nc is not None:
                await nc.close()

manager = ConnectionManager()

@app.websocket("/ws/project/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: int):
    await manager.connect(websocket, project_id)
    try:
        while True:
            # We don't expect client to send much, just keep connection alive
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, project_id)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "OneBoard Autonomous Project Runtime is running"}

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    print(f"VALIDATION ERROR: {exc.errors()}")
    print(f"BODY: {exc.body}")
    return JSONResponse(status_code=422, content={"detail": exc.errors()})

# --- Project Routes ---
from auth import verify_api_key

@app.post("/projects/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    try:
        db_project = models.Project(**project.model_dump())
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        
        # Initialize workspace
        from workspace_manager import WorkspaceManager
        ws_manager = WorkspaceManager(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspaces"))
        ws_manager.initialize_workspace(db_project.id)
        
        return db_project
    except Exception as e:
        import traceback
        error_msg = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/projects/", response_model=List[schemas.Project])
def get_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    projects = db.query(models.Project).offset(skip).limit(limit).all()
    return projects

@app.get("/projects/{project_id}", response_model=schemas.Project)
def get_project(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if db_project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return db_project

@app.get("/projects/{project_id}/metrics")
def get_project_metrics(project_id: int, db: Session = Depends(get_db)):
    tasks = db.query(models.Task).join(models.Milestone).filter(models.Milestone.project_id == project_id).all()
    total_prompt = 0
    total_completion = 0
    for task in tasks:
        usage = task.token_usage or {}
        total_prompt += usage.get("prompt_tokens", 0)
        total_completion += usage.get("completion_tokens", 0)
        
    return {
        "project_id": project_id,
        "tasks_completed": len([t for t in tasks if t.status == "completed"]),
        "tasks_failed": len([t for t in tasks if t.status == "failed"]),
        "total_prompt_tokens": total_prompt,
        "total_completion_tokens": total_completion,
        "total_tokens": total_prompt + total_completion
    }

@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Optional: Delete associated workspace files
    workspace_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspaces", f"project_{project_id}")
    if os.path.exists(workspace_dir):
        import shutil
        import stat
        def handle_remove_readonly(func, path, exc):
            excvalue = exc[1]
            if func in (os.rmdir, os.remove, os.unlink) and excvalue.errno == 13: # Permission denied
                os.chmod(path, stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO) # 0777
                func(path)
            else:
                raise
        try:
            shutil.rmtree(workspace_dir, onerror=handle_remove_readonly)
        except Exception as e:
            print(f"Failed to delete workspace dir: {e}")

    # Manually bulk delete all child tables to prevent Postgres ForeignKey violations
    # Order matters: delete children before parents
    
    # 1. Tasks (depend on Milestones)
    db.query(models.Task).filter(
        models.Task.milestone_id.in_(
            db.query(models.Milestone.id).filter(models.Milestone.project_id == project_id)
        )
    ).delete(synchronize_session=False)
    
    # 2. Project-scoped entities
    db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
    db.query(models.Decision).filter(models.Decision.project_id == project_id).delete(synchronize_session=False)
    db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).delete(synchronize_session=False)
    db.query(models.AgentProfile).filter(models.AgentProfile.project_id == project_id).delete(synchronize_session=False)
    db.query(models.ProjectEvent).filter(models.ProjectEvent.project_id == project_id).delete(synchronize_session=False)
    
    # Optional governance tables (might not exist if not populated, but safe to delete)
    if hasattr(models, 'AgentAccountabilityLog'):
        db.query(models.AgentAccountabilityLog).filter(models.AgentAccountabilityLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'ProjectStateSnapshot'):
        db.query(models.ProjectStateSnapshot).filter(models.ProjectStateSnapshot.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'NatsEventLog'):
        db.query(models.NatsEventLog).filter(models.NatsEventLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'Report'):
        db.query(models.Report).filter(models.Report.project_id == project_id).delete(synchronize_session=False)

    # 3. Milestones (depend on Constitutions)
    db.query(models.Milestone).filter(models.Milestone.project_id == project_id).delete(synchronize_session=False)
    
    # 4. Constitutions (depend on Project)
    db.query(models.Constitution).filter(models.Constitution.project_id == project_id).delete(synchronize_session=False)

    # 5. Finally, delete the Project
    db.query(models.Project).filter(models.Project.id == project_id).delete(synchronize_session=False)
    
    db.commit()
    return {"status": "deleted"}

@app.get("/projects/{project_id}/dashboard")
def get_dashboard_data(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    constitution = db.query(models.Constitution).filter(
        models.Constitution.project_id == project_id,
        models.Constitution.status == "approved"
    ).order_by(models.Constitution.id.desc()).first()
    
    milestones = db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()
    
    tasks = []
    if db_project.current_milestone_id:
        tasks = db.query(models.Task).filter(models.Task.milestone_id == db_project.current_milestone_id).all()
        
    return {
        "project": schemas.Project.model_validate(db_project),
        "constitution": schemas.Constitution.model_validate(constitution) if constitution else None,
        "milestones": [schemas.Milestone.model_validate(m) for m in milestones],
        "active_tasks": [schemas.TaskModel.model_validate(t) for t in tasks]
    }

from fastapi.responses import FileResponse

@app.get("/projects/{project_id}/export")
def export_project(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    workspace_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspaces", f"project_{project_id}")
    if not os.path.exists(workspace_dir):
        raise HTTPException(status_code=404, detail="Workspace not found")
        
    export_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
    os.makedirs(export_dir, exist_ok=True)
    
    zip_path = os.path.join(export_dir, f"project_{project_id}_export")
    shutil.make_archive(zip_path, 'zip', workspace_dir)
    
    return FileResponse(
        path=f"{zip_path}.zip",
        filename=f"oneboard_project_{project_id}.zip",
        media_type="application/zip"
    )

@app.post("/projects/{project_id}/ratify")
def ratify_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    if db_project.status != "planning":
        raise HTTPException(status_code=400, detail="Project must be in planning state to be ratified")
        
    db_project.status = "approved"
    
    # Provision Agent Profiles based on Constitution Staffing Plan
    constitution = db.query(models.Constitution).filter(models.Constitution.project_id == project_id, models.Constitution.status == "approved").first()
    roles_to_spawn = ["Generalist"] # default fallback
    
    if constitution and constitution.staffing_plan:
        if isinstance(constitution.staffing_plan, list):
            roles_to_spawn = []
            for role_item in constitution.staffing_plan:
                if isinstance(role_item, str):
                    roles_to_spawn.append(role_item)
                elif isinstance(role_item, dict) and "role" in role_item:
                    roles_to_spawn.append(role_item["role"])
    
    # Create profiles if they don't exist
    for role_name in roles_to_spawn:
        existing = db.query(models.AgentProfile).filter(
            models.AgentProfile.project_id == project_id,
            models.AgentProfile.role == role_name
        ).first()
        if not existing:
            new_profile = models.AgentProfile(
                project_id=project_id,
                role=role_name,
                responsibilities=["Execute assigned tasks", "Follow constitution constraints"],
                prohibited_actions=["Merge without tests", "Bypass Orchestrator"],
                reputation=100
            )
            db.add(new_profile)

    db.commit()
    db.refresh(db_project)
    
    return {"message": "Project execution authorized by board. Agent profiles provisioned.", "status": db_project.status}

from agents.discovery import DiscoveryAgent
discovery_agent = DiscoveryAgent()

@app.post("/projects/{project_id}/discovery")
def project_discovery(project_id: int, payload: schemas.DiscoveryInput, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Append user message
    history = db_project.discovery_history[:] if db_project.discovery_history else []
    history.append({"role": "board", "content": payload.message})
    
    # Generate LLM response
    response = discovery_agent.process_intent(db_project.description or db_project.name, history)
    
    # Append system message
    content = response.get("message", "Processing...")
    if "questions" in response and response["questions"]:
        content += "\n\nQuestions:\n" + "\n".join(f"- {q}" for q in response["questions"])
    elif "report" in response and response["report"]:
        content += "\n\nReport:\n" + json.dumps(response["report"], indent=2)
    
    history.append({"role": "system", "content": content})
    
    # Update DB
    db_project.discovery_history = history
    db.commit()
    db.refresh(db_project)
    
    return response

# --- Constitution Routes ---
@app.post("/constitutions/", response_model=schemas.Constitution)
def create_constitution(constitution: schemas.ConstitutionCreate, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_constitution = models.Constitution(**constitution.model_dump())
    db.add(db_constitution)
    db.commit()
    db.refresh(db_constitution)
    return db_constitution

@app.post("/constitutions/{constitution_id}/approve", response_model=schemas.Constitution)
def approve_constitution(constitution_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_constitution = db.query(models.Constitution).filter(models.Constitution.id == constitution_id).first()
    if not db_constitution:
        raise HTTPException(status_code=404, detail="Constitution not found")
    
    # State machine logic
    if db_constitution.status == "approved":
        raise HTTPException(status_code=400, detail="Already approved")
        
    import datetime
    db_constitution.status = "approved"
    db_constitution.approved_at = datetime.datetime.utcnow()
    db_constitution.approved_by = "board" # Hardcoded for v1 MVP
    
    # Update project state
    db_project = db.query(models.Project).filter(models.Project.id == db_constitution.project_id).first()
    if db_project:
        db_project.status = "planning"
        db.commit()
            
    db.commit()
    db.refresh(db_constitution)
    return db_constitution

# --- Milestone Routes ---
@app.post("/milestones/", response_model=schemas.Milestone)
def create_milestone(milestone: schemas.MilestoneCreate, db: Session = Depends(get_db)):
    db_milestone = models.Milestone(**milestone.model_dump())
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    return db_milestone

@app.get("/projects/{project_id}/milestones", response_model=List[schemas.Milestone])
def get_project_milestones(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()

from orchestrator import async_dispatch_task

@app.post("/milestones/{milestone_id}/approve", response_model=schemas.Milestone)
async def approve_milestone(milestone_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    milestone = db.query(models.Milestone).filter(models.Milestone.id == milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
        
    if milestone.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft milestones can be approved")
        
    project = db.query(models.Project).filter(models.Project.id == milestone.project_id).first()
    if not project or project.status != "approved" and project.status != "executing":
        raise HTTPException(status_code=403, detail="Execution requires board ratification")
        
    milestone.status = "active"
    
    # Update project current milestone
    project = db.query(models.Project).filter(models.Project.id == milestone.project_id).first()
    if project:
        project.current_milestone_id = milestone.id
        
    # Generate tasks dynamically via Orchestrator/Planner
    tasks = db.query(models.Task).filter(models.Task.milestone_id == milestone.id).all()
    if not tasks:
        db_constitution = db.query(models.Constitution).filter(models.Constitution.project_id == project.id).order_by(models.Constitution.id.desc()).first()
        if db_constitution:
            strategy_artifact = db.query(models.Artifact).filter(
                models.Artifact.project_id == project.id,
                models.Artifact.type == "architecture_document"
            ).order_by(models.Artifact.id.desc()).first()
            strategy_content = strategy_artifact.content if strategy_artifact else ""

            from agents.planner import PlannerAgent
            planner = PlannerAgent()
            plan_res = await asyncio.to_thread(
                planner.generate_tasks_for_milestone, project, db_constitution, milestone, strategy_content
            )
            tasks_data = plan_res.get("tasks", [])
            for t_data in tasks_data:
                new_task = models.Task(
                    milestone_id=milestone.id,
                    assigned_agent=t_data.get("assigned_agent", "Software Engineer"),
                    instruction=t_data.get("instruction", "Proceed with milestone tasks."),
                    status="pending"
                )
                db.add(new_task)
            db.commit()
            tasks = db.query(models.Task).filter(models.Task.milestone_id == milestone.id).all()

    # Update tasks to pending and dispatch
    for task in tasks:
        if task.status in ("draft", "pending"):
            task.status = "pending"
            await async_dispatch_task(task.id, task.assigned_agent)
            
    db.commit()
    db.refresh(milestone)
    return milestone

import asyncio
# start_workers/stop_workers were removed as we use NATS background workers in main orchestrator
# Keeping endpoints for compatibility if needed.

# --- Config Routes ---
@app.get("/config", response_model=List[schemas.SystemConfig])
def get_configs(db: Session = Depends(get_db)):
    return db.query(models.SystemConfig).all()

@app.post("/config", response_model=schemas.SystemConfig)
def update_config(config: schemas.SystemConfigCreate, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_config = db.query(models.SystemConfig).filter(models.SystemConfig.role == config.role).first()
    if db_config:
        db_config.model_name = config.model_name
        db_config.endpoint_url = config.endpoint_url
    else:
        db_config = models.SystemConfig(**config.model_dump())
        db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

import httpx

@app.get("/config/models")
async def get_ollama_models():
    try:
        from config import OLLAMA_HOST
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=5.0)
            if response.status_code == 200:
                return response.json()
            return {"models": []}
    except Exception as e:
        print(f"Error fetching Ollama models: {e}")
        return {"models": []}

from pydantic import BaseModel
class PullRequest(BaseModel):
    name: str

@app.post("/config/pull")
async def pull_ollama_model(req: PullRequest, _auth=Depends(verify_api_key)):
    try:
        async with httpx.AsyncClient() as client:
            # Note: stream=False blocks until finished which might take a long time and time out
            response = await client.post("http://localhost:11434/api/pull", json={"name": req.name, "stream": False}, timeout=300.0)
            if response.status_code == 200:
                return {"status": "success"}
            return {"status": "error"}
    except Exception as e:
        print(f"Error pulling model: {e}")
        return {"status": "error"}


# --- Task Routes ---
@app.post("/tasks/", response_model=schemas.TaskModel)
async def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # Dispatch to Execution Plane via NATS
    await async_dispatch_task(db_task.id, db_task.assigned_agent)
    
    return db_task

@app.get("/milestones/{milestone_id}/tasks", response_model=List[schemas.TaskModel])
def get_milestone_tasks(milestone_id: int, db: Session = Depends(get_db)):
    return db.query(models.Task).filter(models.Task.milestone_id == milestone_id).all()

from agents.planner import PlannerAgent
from agents.strategy import StrategyAgent
from agents.auditor import AuditorAgent

planner_agent = PlannerAgent()

@app.post("/projects/{project_id}/strategy_audit")
def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    db_constitution = db.query(models.Constitution).filter(models.Constitution.project_id == project_id).order_by(models.Constitution.id.desc()).first()
    if not db_constitution:
        raise HTTPException(status_code=400, detail="Constitution not found")
        
    strategy_agent = StrategyAgent()
    strategy = strategy_agent.design_architecture(db_constitution)
    
    auditor_agent = AuditorAgent()
    audit_result = auditor_agent.audit_plan(db_constitution, strategy)
    
    attempts = 0
    MAX_AUDIT_ROUNDS = 3
    while not audit_result.get("approved", False) and attempts < MAX_AUDIT_ROUNDS:
        feedback = audit_result.get("feedback", "")
        required_changes = audit_result.get("required_changes", [])
        combined_feedback = feedback
        if required_changes:
            combined_feedback += "\n\nRequired Changes:\n" + "\n".join(f"- {c}" for c in required_changes)
        strategy = strategy_agent.revise_architecture(db_constitution, strategy, combined_feedback)
        audit_result = auditor_agent.audit_plan(db_constitution, strategy)
        attempts += 1
        
    if not audit_result.get("approved", True):
        # Failed to converge after negotiation, write feedback to discovery chat
        history = db_project.discovery_history[:] if db_project.discovery_history else []
        history.append({
            "role": "system", 
            "content": f"**Architecture Rejected after 3 Negotiation Rounds**\n\nThe Strategy Agent and Auditor Agent failed to reach a consensus. The Auditor left the following critical feedback on your requirements:\n\n*\"{audit_result.get('feedback')}\"*\n\nPlease redefine your project scope or technical constraints to address these issues."
        })
        db_project.discovery_history = history
    
    # Save as artifacts
    import json
    strategy_artifact = models.Artifact(
        project_id=project_id,
        owner="Strategy",
        type="architecture_document",
        path_or_uri="architecture.json",
        content=json.dumps(strategy),
        review_status="approved" if audit_result.get("approved", True) else "rejected"
    )
    db.add(strategy_artifact)
    
    audit_artifact = models.Artifact(
        project_id=project_id,
        owner="Auditor",
        type="audit_report",
        path_or_uri="audit.json",
        content=json.dumps(audit_result),
        review_status="approved"
    )
    db.add(audit_artifact)
    db.commit()
    
    return {"strategy": strategy, "audit": audit_result}

@app.post("/projects/{project_id}/plan")
async def generate_project_plan(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    if db_project.status != "approved":
        raise HTTPException(status_code=403, detail="Execution requires board ratification")
        
    db_constitution = db.query(models.Constitution).filter(models.Constitution.project_id == project_id).order_by(models.Constitution.id.desc()).first()
    if not db_constitution or db_constitution.status != "approved":
        raise HTTPException(status_code=400, detail="Project does not have an approved constitution")
        
    strategy_artifact = db.query(models.Artifact).filter(
        models.Artifact.project_id == project_id,
        models.Artifact.type == "architecture_document"
    ).order_by(models.Artifact.id.desc()).first()
    strategy_content = strategy_artifact.content if strategy_artifact else ""
        
    plan = await asyncio.to_thread(planner_agent.generate_plan, db_project, db_constitution, strategy_content)
    
    # Create Milestone
    milestone_data = plan.get("milestone", {})
    db_milestone = models.Milestone(
        project_id=project_id,
        constitution_id=db_constitution.id,
        title=milestone_data.get("title", "Phase 1"),
        description=milestone_data.get("description", ""),
        completion_criteria=milestone_data.get("completion_criteria", ""),
        status="draft"
    )
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    
    # Update project current milestone
    db_project.current_milestone_id = db_milestone.id
    # Keep status as approved since milestone needs board review
    # db_project.status = "executing"
    db.commit()
    
    # Create Draft Tasks — NOT dispatched until board approves the milestone
    tasks_data = plan.get("tasks", [])
    for task_data in tasks_data:
        db_task = models.Task(
            milestone_id=db_milestone.id,
            assigned_agent=task_data.get("assigned_agent", "Generalist"),
            instruction=task_data.get("instruction", ""),
            status="draft"  # Governance gate: tasks only become 'pending' after board approves milestone
        )
        db.add(db_task)
    db.commit()
    tasks_count = db.query(models.Task).filter(models.Task.milestone_id == db_milestone.id).count()
        
    return {"message": "Plan generated. Milestone is in DRAFT — awaiting board approval.", "milestone_id": db_milestone.id, "tasks_count": tasks_count}

# --- Artifact Routes ---
@app.get("/artifacts/{artifact_id}", response_model=schemas.Artifact)
def get_artifact(artifact_id: int, db: Session = Depends(get_db)):
    artifact = db.query(models.Artifact).filter(models.Artifact.id == artifact_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return artifact

from fastapi import BackgroundTasks

@app.post("/artifacts/{artifact_id}/review")
async def review_artifact(artifact_id: int, review: schemas.ReviewInput, background_tasks: BackgroundTasks, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    artifact = db.query(models.Artifact).filter(models.Artifact.id == artifact_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
        
    artifact.review_status = review.status
    db.commit()
    
    if review.status == "rejected":
        # Spawn a new task to fix the code
        original_task = db.query(models.Task).filter(models.Task.output_artifact_id == artifact_id).first()
        assigned_agent = original_task.assigned_agent if original_task else "Software Engineer"
        
        task_milestone = artifact.milestone_id
        if not task_milestone:
            project = db.query(models.Project).filter(models.Project.id == artifact.project_id).first()
            task_milestone = project.current_milestone_id if project else None
            
        db_task = models.Task(
            milestone_id=task_milestone,
            assigned_agent=assigned_agent,
            instruction=f"Update the previous artifact. Feedback from user: {review.comments}",
            status="pending"
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        # Dispatch to Execution Plane via NATS
        await async_dispatch_task(db_task.id, db_task.assigned_agent)
        
        return {"message": "Artifact rejected, new task dispatched.", "new_task_id": db_task.id}
        
    elif review.status == "approved":
        # Trigger orchestrator to check if milestone is complete
        background_tasks.add_task(process_project, artifact.project_id, artifact.milestone_id)
        return {"message": "Artifact approved. Orchestrator evaluating milestone state."}

                
    return {"message": "Artifact approved."}

@app.get("/projects/{project_id}/artifacts", response_model=List[schemas.Artifact])
def get_project_artifacts(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Artifact).filter(models.Artifact.project_id == project_id).all()

@app.get("/projects/{project_id}/events")
def get_project_events(project_id: int, limit: int = 50, db: Session = Depends(get_db)):
    events = db.query(models.ProjectEvent).filter(models.ProjectEvent.project_id == project_id).order_by(models.ProjectEvent.id.desc()).limit(limit).all()
    # Need to convert SQLAlchemy models to dict properly before returning, dropping SA instance state
    event_list = []
    for e in reversed(events):
        event_dict = {
            "id": e.id,
            "project_id": e.project_id,
            "agent_id": e.agent_id,
            "role": e.role,
            "content": e.content,
            "type": e.type,
            "timestamp": e.timestamp.isoformat() + "Z" if e.timestamp else None
        }
        event_list.append(event_dict)
    return {"events": event_list}

@app.post("/projects/{project_id}/refine")
def refine_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    db_project.status = "draft"
    db.commit()
    return {"status": "success"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)