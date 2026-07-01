import os
import sys
import asyncio
from typing import TypedDict, Any

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models
from database import SessionLocal
from workspace_manager import WorkspaceManager
from agents.planner import PlannerAgent
from logger import get_logger
from langgraph.graph import StateGraph, START, END

logger = get_logger("orchestrator_agent")

from agents.worker import publish_sync_event



class OrchestratorState(TypedDict):
    project_id: int
    milestone_id: int
    action_taken: str


def assess_state_node(state: OrchestratorState):
    db = SessionLocal()
    try:
        milestone = db.query(models.Milestone).filter(models.Milestone.id == state["milestone_id"]).first()
        project = db.query(models.Project).filter(models.Project.id == state["project_id"]).first()
        
        if not project or project.status not in ("approved", "executing"):
            state["action_taken"] = "none"
            return state

        if not milestone or milestone.status != "active":
            state["action_taken"] = "none"
            return state

        uncompleted_tasks = db.query(models.Task).filter(
            models.Task.milestone_id == state["milestone_id"],
            models.Task.status != 'completed',
            models.Task.status != 'failed'
        ).count()
        
        failed_tasks = db.query(models.Task).filter(
            models.Task.milestone_id == state["milestone_id"],
            models.Task.status == 'failed'
        ).count()
        
        pending_artifacts = db.query(models.Artifact).filter(
            models.Artifact.milestone_id == state["milestone_id"],
            models.Artifact.review_status == 'pending'
        ).count()
        
        if failed_tasks > 0:
            state["action_taken"] = "escalate"
        elif uncompleted_tasks == 0 and pending_artifacts == 0:
            state["action_taken"] = "complete_milestone"
        else:
            state["action_taken"] = "wait"
    finally:
        db.close()
    return state


def escalate_node(state: OrchestratorState):
    logger.warning("Escalating milestone due to failed tasks", extra={"project_id": state["project_id"]})
    db = SessionLocal()
    try:
        milestone = db.query(models.Milestone).filter(models.Milestone.id == state["milestone_id"]).first()
        if milestone and milestone.status != "blocked":
            milestone.status = "blocked"
            db.commit()
            publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", f"Milestone blocked due to task failures. Manual intervention required.", "error")
    finally:
        db.close()
    return state


def complete_milestone_node(state: OrchestratorState):
    logger.info("Completing milestone", extra={"project_id": state["project_id"]})
    db = SessionLocal()
    try:
        milestone = db.query(models.Milestone).filter(models.Milestone.id == state["milestone_id"]).first()
        if not milestone:
            return state
            
        milestone.status = "completed"
        db.commit()
        
        publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", f"Milestone '{milestone.title}' completed successfully.", "success")
        
        # Merge workspace branches
        ws_manager = WorkspaceManager(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workspaces"))
        ws_manager.merge_agent_branches(state["project_id"])
        publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", f"Merged agent branches into main workspace.")
        
        # Generate next milestone
        project = db.query(models.Project).filter(models.Project.id == milestone.project_id).first()
        constitution = db.query(models.Constitution).filter(models.Constitution.id == milestone.constitution_id).first()
        completed_milestones = db.query(models.Milestone).filter(
            models.Milestone.project_id == project.id,
            models.Milestone.status == "completed"
        ).all()
        
        # Write Report for this milestone
        report = models.Report(
            project_id=project.id,
            milestone_id=milestone.id,
            summary=f"Milestone '{milestone.title}' completed successfully.",
            completed_items=f"{len(completed_milestones)} milestones completed so far.",
            next_steps="Evaluating next steps..."
        )
        db.add(report)
        db.commit()
        
        # Check Terminal State: detect from constitution's milestones_plan, fallback to 5
        planned_count = 5  # default
        if constitution and constitution.milestones_plan:
            try:
                plan = constitution.milestones_plan
                if isinstance(plan, list):
                    planned_count = len(plan)
                elif isinstance(plan, dict) and "milestones" in plan:
                    planned_count = len(plan["milestones"])
            except Exception:
                pass
        
        if len(completed_milestones) >= planned_count:
            project.status = "completed"
            report.next_steps = "Project execution finished."
            db.commit()
            publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", f"All {planned_count} milestones completed. Project execution finished.", "success")
            return state
        
        if constitution:
            publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", "Generating next draft milestone...")
            
            strategy_artifact = db.query(models.Artifact).filter(
                models.Artifact.project_id == project.id,
                models.Artifact.type == "architecture_document"
            ).order_by(models.Artifact.id.desc()).first()
            strategy_content = strategy_artifact.content if strategy_artifact else ""
            
            planner_agent = PlannerAgent()
            plan = planner_agent.generate_next_milestone(project, constitution, completed_milestones, strategy_content=strategy_content)
            
            milestone_data = plan.get("milestone", {})
            new_milestone = models.Milestone(
                project_id=project.id,
                constitution_id=constitution.id,
                title=milestone_data.get("title", f"Phase {len(completed_milestones) + 1}"),
                description=milestone_data.get("description", ""),
                completion_criteria=milestone_data.get("completion_criteria", ""),
                status="draft" # Starts in draft for board review!
            )
            db.add(new_milestone)
            db.commit()
            db.refresh(new_milestone)
            
            # Create Draft Tasks
            tasks_data = plan.get("tasks", [])
            for task_data in tasks_data:
                db_task = models.Task(
                    milestone_id=new_milestone.id,
                    assigned_agent=task_data.get("assigned_agent", "Generalist"),
                    instruction=task_data.get("instruction", ""),
                    status="draft" 
                )
                db.add(db_task)
            db.commit()
            
            project.current_milestone_id = new_milestone.id
            db.commit()
            
            publish_sync_event(state["project_id"], "Orchestrator", "Orchestrator", f"Drafted next milestone: '{new_milestone.title}'. Awaiting board approval.")
        
    finally:
        db.close()
    return state


def routing_logic(state: OrchestratorState):
    action = state.get("action_taken")
    if action == "escalate":
        return "escalate"
    elif action == "complete_milestone":
        return "complete_milestone"
    return "end"


def build_orchestrator_graph():
    builder = StateGraph(OrchestratorState)
    builder.add_node("assess", assess_state_node)
    builder.add_node("escalate", escalate_node)
    builder.add_node("complete_milestone", complete_milestone_node)
    builder.add_node("end", lambda state: state)
    
    builder.add_edge(START, "assess")
    builder.add_conditional_edges("assess", routing_logic)
    builder.add_edge("escalate", "end")
    builder.add_edge("complete_milestone", "end")
    builder.add_edge("end", END)
    
    return builder.compile()


async def process_project(project_id: int, milestone_id: int):
    """Entry point to trigger the orchestrator logic for a project."""
    graph = build_orchestrator_graph()
    initial_state = OrchestratorState(
        project_id=project_id,
        milestone_id=milestone_id,
        action_taken="none"
    )
    # We use invoke because the nodes are mostly sync DB operations and HTTP calls (if synchronous)
    # Actually `planner_agent` is synchronous so we can use `invoke` safely or `asyncio.to_thread`
    await asyncio.to_thread(graph.invoke, initial_state)
