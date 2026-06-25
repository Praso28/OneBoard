import sys
import io
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

import models, schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="OneBoard MVP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
@app.post("/projects/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    try:
        db_project = models.Project(**project.dict())
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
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
        "project": schemas.Project.from_orm(db_project),
        "constitution": schemas.Constitution.from_orm(constitution) if constitution else None,
        "milestones": [schemas.Milestone.from_orm(m) for m in milestones],
        "active_tasks": [schemas.TaskModel.from_orm(t) for t in tasks]
    }

import shutil
import os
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

from agents.discovery import DiscoveryAgent
discovery_agent = DiscoveryAgent()

@app.post("/projects/{project_id}/discovery")
def project_discovery(project_id: int, payload: schemas.DiscoveryInput, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Append user message
    history = db_project.discovery_history[:] if db_project.discovery_history else []
    history.append({"role": "board", "content": payload.message})
    
    # Generate LLM response
    response = discovery_agent.process_intent(db_project.description or db_project.name, history)
    
    # Append system message
    history.append({"role": "system", "content": response.get("message", "Processing...")})
    
    # Update DB
    db_project.discovery_history = history
    db.commit()
    db.refresh(db_project)
    
    return response

# --- Constitution Routes ---
@app.post("/constitutions/", response_model=schemas.Constitution)
def create_constitution(constitution: schemas.ConstitutionCreate, db: Session = Depends(get_db)):
    db_constitution = models.Constitution(**constitution.dict())
    db.add(db_constitution)
    db.commit()
    db.refresh(db_constitution)
    return db_constitution

@app.post("/constitutions/{constitution_id}/approve", response_model=schemas.Constitution)
def approve_constitution(constitution_id: int, db: Session = Depends(get_db)):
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
    
    # Update project state and generate milestones
    db_project = db.query(models.Project).filter(models.Project.id == db_constitution.project_id).first()
    if db_project:
        db_project.status = "approved"
        
        milestone_plan = db_constitution.milestones_plan or []
        created_milestones = []
        for index, m_plan in enumerate(milestone_plan):
            title = m_plan.get("title", f"Milestone {index + 1}")
            desc = m_plan.get("description", "Auto-generated milestone.")
            status = "active" if index == 0 else "draft"
            
            new_milestone = models.Milestone(
                project_id=db_project.id,
                constitution_id=db_constitution.id,
                title=title,
                description=desc,
                status=status
            )
            db.add(new_milestone)
            created_milestones.append(new_milestone)
            
        db.commit()
        
        if created_milestones:
            db.refresh(created_milestones[0])
            db_project.current_milestone_id = created_milestones[0].id
            db.commit()
            
    db.commit()
    db.refresh(db_constitution)
    return db_constitution

# --- Milestone Routes ---
@app.post("/milestones/", response_model=schemas.Milestone)
def create_milestone(milestone: schemas.MilestoneCreate, db: Session = Depends(get_db)):
    db_milestone = models.Milestone(**milestone.dict())
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    return db_milestone

@app.get("/projects/{project_id}/milestones", response_model=List[schemas.Milestone])
def get_project_milestones(project_id: int, db: Session = Depends(get_db)):
    return db.query(models.Milestone).filter(models.Milestone.project_id == project_id).all()

@app.post("/milestones/{milestone_id}/approve", response_model=schemas.Milestone)
def approve_milestone(milestone_id: int, db: Session = Depends(get_db)):
    milestone = db.query(models.Milestone).filter(models.Milestone.id == milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
        
    if milestone.status != "draft":
        raise HTTPException(status_code=400, detail="Only draft milestones can be approved")
        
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
            from agents.planner import PlannerAgent
            planner = PlannerAgent()
            plan_res = planner.generate_tasks_for_milestone(project, db_constitution, milestone)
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
            dispatch_task(task.id)
            
    db.commit()
    db.refresh(milestone)
    return milestone

import asyncio
from orchestrator import background_worker, dispatch_task

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(background_worker())

# --- Task Routes ---
@app.post("/tasks/", response_model=schemas.TaskModel)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    db_task = models.Task(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # Dispatch to Execution Plane
    dispatch_task(db_task.id)
    
    return db_task

@app.get("/milestones/{milestone_id}/tasks", response_model=List[schemas.TaskModel])
def get_milestone_tasks(milestone_id: int, db: Session = Depends(get_db)):
    return db.query(models.Task).filter(models.Task.milestone_id == milestone_id).all()

from agents.planner import PlannerAgent
planner_agent = PlannerAgent()

@app.post("/projects/{project_id}/plan")
def generate_project_plan(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    db_constitution = db.query(models.Constitution).filter(models.Constitution.project_id == project_id).order_by(models.Constitution.id.desc()).first()
    if not db_constitution or db_constitution.status != "approved":
        raise HTTPException(status_code=400, detail="Project does not have an approved constitution")
        
    plan = planner_agent.generate_plan(db_project, db_constitution)
    
    # Create Milestone
    milestone_data = plan.get("milestone", {})
    db_milestone = models.Milestone(
        project_id=project_id,
        constitution_id=db_constitution.id,
        title=milestone_data.get("title", "Phase 1"),
        description=milestone_data.get("description", ""),
        completion_criteria=milestone_data.get("completion_criteria", ""),
        status="active"
    )
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    
    # Update project current milestone
    db_project.current_milestone_id = db_milestone.id
    db_project.status = "executing"
    db.commit()
    
    # Create Tasks
    tasks_data = plan.get("tasks", [])
    created_tasks = []
    for task_data in tasks_data:
        db_task = models.Task(
            milestone_id=db_milestone.id,
            assigned_agent=task_data.get("assigned_agent", "Generalist"),
            instruction=task_data.get("instruction", ""),
            status="pending"
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        created_tasks.append(db_task)
        
        # Dispatch to Execution Plane
        dispatch_task(db_task.id)
        
    return {"message": "Plan generated successfully", "milestone_id": db_milestone.id, "tasks_count": len(created_tasks)}

# --- Artifact Routes ---
@app.get("/artifacts/{artifact_id}", response_model=schemas.Artifact)
def get_artifact(artifact_id: int, db: Session = Depends(get_db)):
    artifact = db.query(models.Artifact).filter(models.Artifact.id == artifact_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return artifact

@app.post("/artifacts/{artifact_id}/review")
def review_artifact(artifact_id: int, review: schemas.ReviewInput, db: Session = Depends(get_db)):
    artifact = db.query(models.Artifact).filter(models.Artifact.id == artifact_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
        
    artifact.review_status = review.status
    db.commit()
    
    if review.status == "rejected":
        # Spawn a new task to fix the code
        original_task = db.query(models.Task).filter(models.Task.output_artifact_id == artifact_id).first()
        assigned_agent = original_task.assigned_agent if original_task else "Backend Developer"
        
        db_task = models.Task(
            milestone_id=artifact.milestone_id,
            assigned_agent=assigned_agent,
            instruction=f"Update the previous artifact. Feedback from user: {review.comments}",
            status="pending"
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        # Dispatch to Execution Plane
        dispatch_task(db_task.id)
        
        return {"message": "Artifact rejected, new task dispatched.", "new_task_id": db_task.id}
        
    elif review.status == "approved":
        # Check if the entire milestone is completed
        uncompleted_tasks = db.query(models.Task).filter(
            models.Task.milestone_id == artifact.milestone_id,
            models.Task.status != 'completed',
            models.Task.status != 'failed' # Don't block if something permanently failed, though usually we retry
        ).count()
        
        pending_artifacts = db.query(models.Artifact).filter(
            models.Artifact.milestone_id == artifact.milestone_id,
            models.Artifact.review_status == 'pending'
        ).count()
        
        if uncompleted_tasks == 0 and pending_artifacts == 0:
            # Complete the milestone
            milestone = db.query(models.Milestone).filter(models.Milestone.id == artifact.milestone_id).first()
            if milestone and milestone.status != "completed":
                milestone.status = "completed"
                db.commit()
                
                # Automatically generate next milestone in Draft state
                project = db.query(models.Project).filter(models.Project.id == milestone.project_id).first()
                constitution = db.query(models.Constitution).filter(models.Constitution.id == milestone.constitution_id).first()
                completed_milestones = db.query(models.Milestone).filter(
                    models.Milestone.project_id == project.id,
                    models.Milestone.status == "completed"
                ).all()
                
                plan = planner_agent.generate_next_milestone(project, constitution, completed_milestones)
                
                milestone_data = plan.get("milestone", {})
                new_milestone = models.Milestone(
                    project_id=project.id,
                    constitution_id=constitution.id,
                    title=milestone_data.get("title", f"Phase {len(completed_milestones) + 1}"),
                    description=milestone_data.get("description", ""),
                    completion_criteria=milestone_data.get("completion_criteria", ""),
                    status="draft" # Starts in draft for human review!
                )
                db.add(new_milestone)
                db.commit()
                db.refresh(new_milestone)
                
                # Create Tasks (pending draft activation)
                tasks_data = plan.get("tasks", [])
                for task_data in tasks_data:
                    db_task = models.Task(
                        milestone_id=new_milestone.id,
                        assigned_agent=task_data.get("assigned_agent", "Generalist"),
                        instruction=task_data.get("instruction", ""),
                        status="draft" # draft status so they don't get picked up yet
                    )
                    db.add(db_task)
                db.commit()
                
                return {"message": "Artifact approved. Milestone completed. New draft milestone generated."}
                
    return {"message": "Artifact approved."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)