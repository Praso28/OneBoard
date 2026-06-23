import asyncio
import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models, schemas
from database import SessionLocal
from sqlalchemy.orm import Session
from llm import default_llm

class WorkerAgent:
    def __init__(self, agent_id: str, role: str):
        self.agent_id = agent_id
        self.role = role

    async def process_task(self, task_id: int):
        db: Session = SessionLocal()
        try:
            # 1. Fetch Task
            task = db.query(models.Task).filter(models.Task.id == task_id).first()
            if not task:
                return

            task.status = "running"
            db.commit()

            print(f"[{self.role} Agent {self.agent_id}] Processing Task {task_id}: {task.instruction}")

            # 2. Prepare Prompt based on Role
            workspace_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workspaces", f"project_{task.milestone.project_id}")
            os.makedirs(workspace_dir, exist_ok=True)
            
            # Context Engineering: List existing files in workspace
            workspace_files = []
            for root, dirs, files in os.walk(workspace_dir):
                for f in files:
                    rel_dir = os.path.relpath(root, workspace_dir)
                    if rel_dir == ".":
                        workspace_files.append(f)
                    else:
                        workspace_files.append(os.path.join(rel_dir, f))
            
            context_string = "\nCurrently existing files in your workspace:\n"
            if workspace_files:
                for f in workspace_files:
                    context_string += f"- {f}\n"
            else:
                context_string += "(Workspace is currently empty)\n"

            system_prompt = f"""
            You are a specialized autonomous coding agent operating within the OneBoard Project Runtime.
            Your role is: {self.role}.
            You must output a structured JSON response containing the code you wrote and the file path where it should be saved.
            You are working in this root directory: {workspace_dir}
            {context_string}
            
            Expected JSON format:
            {{
                "file_path": "<relative path inside the workspace, e.g. src/index.js>",
                "code": "<your complete, production-ready code>",
                "notes": "<any findings, blockers, or explanations>"
            }}
            """

            # 3. Call LLM (In real system, we'd pass constitution context here)
            response = default_llm.query_json(system_prompt=system_prompt, user_prompt=task.instruction)

            # 4. Generate Artifact and Write to Disk
            import json
            code_content = response.get("code", response.get("content", str(response)))
            if isinstance(code_content, (dict, list)):
                code_content = json.dumps(code_content)
            elif not isinstance(code_content, str):
                code_content = str(code_content)
                
            relative_path = response.get("file_path", f"output_task_{task_id}.txt")
            absolute_path = os.path.join(workspace_dir, relative_path)
            
            # Ensure subdirectories exist
            os.makedirs(os.path.dirname(absolute_path), exist_ok=True)
            
            with open(absolute_path, "w", encoding="utf-8") as f:
                f.write(code_content)
                
            notes = response.get("notes", "Code generated successfully.")

            artifact = models.Artifact(
                project_id=task.milestone.project_id,
                milestone_id=task.milestone_id,
                owner=self.agent_id,
                type="code_file",
                path_or_uri=absolute_path,
                content=code_content,
                review_status="pending"
            )
            db.add(artifact)
            db.commit()
            db.refresh(artifact)

            # 5. Complete Task
            task.status = "completed"
            task.completed_at = datetime.datetime.utcnow()
            task.output_artifact_id = artifact.id
            task.notes = notes
            db.commit()

            print(f"[{self.role} Agent {self.agent_id}] Completed Task {task_id}. Artifact ID: {artifact.id}")

        except Exception as e:
            print(f"Agent Error: {e}")
            db.rollback() # Rollback the failed transaction first
            if 'task' in locals() and task:
                task.status = "failed"
                task.notes = f"Error: {str(e)}"
                db.commit()
        finally:
            db.close()
