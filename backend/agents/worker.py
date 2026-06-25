import asyncio
import datetime
import sys
import os

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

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

            safe_instruction = task.instruction.encode('ascii', errors='replace').decode('ascii')
            print(f"[{self.role} Agent {self.agent_id}] Processing Task {task_id}: {safe_instruction}")

            # 2. Prepare Prompt based on Role
            workspace_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workspaces", f"project_{task.milestone.project_id}")
            os.makedirs(workspace_dir, exist_ok=True)
            
            # Context Engineering: Read existing files in workspace
            workspace_files = []
            file_contents_context = ""
            for root, dirs, files in os.walk(workspace_dir):
                for f in files:
                    # Skip common binaries or heavy folders
                    if any(x in root for x in ['node_modules', '.git', '__pycache__']):
                        continue
                    if f.endswith(('.png', '.jpg', '.jpeg', '.zip', '.pdf')):
                        continue
                        
                    rel_dir = os.path.relpath(root, workspace_dir)
                    rel_path = f if rel_dir == "." else os.path.join(rel_dir, f)
                    abs_path = os.path.join(root, f)
                    
                    try:
                        with open(abs_path, 'r', encoding='utf-8') as f_read:
                            content = f_read.read()
                            # Limit reading massive files
                            if len(content) > 15000:
                                content = content[:15000] + "\n...[TRUNCATED]"
                            file_contents_context += f"--- {rel_path} ---\n{content}\n\n"
                    except:
                        pass
                        
                    workspace_files.append(rel_path)
            
            context_string = "\nCurrently existing files and their contents in your workspace:\n"
            if workspace_files:
                context_string += file_contents_context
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
                "file_path": "<relative path inside the workspace, e.g. index.html, server.py, or package.json>",
                "code": "<your complete, production-ready code>",
                "notes": "<any findings, blockers, or explanations>"
            }}
            """

            # 3. Call LLM (In real system, we'd pass constitution context here)
            response = default_llm.query_json(system_prompt=system_prompt, user_prompt=task.instruction)
            if "error" in response:
                raise Exception(f"LLM query failed: {response['error']}")

            # 4. Generate Artifact and Write to Disk
            import json
            import subprocess
            
            # Validation Loop
            max_retries = 2
            validation_error = None
            for attempt in range(max_retries + 1):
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
                    
                # Harness Validation
                validation_error = None
                if absolute_path.endswith(".js") or absolute_path.endswith(".ts"):
                    try:
                        # Basic syntax check for JS/TS (node -c does not support JSX natively without babel, so we limit to js/ts)
                        subprocess.run(["node", "-c", absolute_path], check=True, capture_output=True, text=True)
                    except subprocess.CalledProcessError as e:
                        validation_error = e.stderr
                    except FileNotFoundError:
                        print("Warning: 'node' executable not found. Skipping JS/TS syntax validation.")
                elif absolute_path.endswith(".py"):
                    try:
                        subprocess.run([sys.executable, "-m", "py_compile", absolute_path], check=True, capture_output=True, text=True)
                    except subprocess.CalledProcessError as e:
                        validation_error = e.stderr
                elif absolute_path.endswith(".json"):
                    try:
                        json.loads(code_content)
                    except json.JSONDecodeError as e:
                        validation_error = str(e)
                
                if validation_error and attempt < max_retries:
                    safe_validation_error = str(validation_error).encode('ascii', errors='replace').decode('ascii')
                    print(f"[{self.role}] Harness caught an error on {relative_path}: {safe_validation_error}. Retrying ({attempt+1}/{max_retries})...")
                    feedback_prompt = f"Your previous code output for {relative_path} had the following syntax error:\n{validation_error}\nPlease fix the error and return the corrected JSON."
                    response = default_llm.query_json(system_prompt=system_prompt, user_prompt=task.instruction + "\n\n" + feedback_prompt)
                    continue
                else:
                    break
                
            notes = response.get("notes", "Code generated successfully.")
            if validation_error:
                notes += f"\n\nWARNING: Code generated with validation errors: {validation_error}"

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
            safe_err = str(e).encode('ascii', errors='replace').decode('ascii')
            print(f"Agent Error: {safe_err}")
            db.rollback() # Rollback the failed transaction first
            if 'task' in locals() and task:
                task.status = "failed"
                task.notes = f"Error: {str(e)}"
                db.commit()
        finally:
            db.close()
