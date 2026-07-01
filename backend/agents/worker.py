import asyncio
import datetime
import sys
import os
import subprocess
from typing import TypedDict, Any, List

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import models
from database import SessionLocal
from sqlalchemy.orm import Session
from llm import default_llm, LLMProvider
from workspace_manager import WorkspaceManager
from rag_pipeline import retrieve_relevant_code
from memory_manager import MemoryManager
from logger import get_logger

logger = get_logger("worker")

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool

import threading
import queue

_nats_queue = queue.Queue()
_publisher_thread = None

def _publisher_worker():
    import nats
    from config import NATS_URL
    
    async def _run():
        try:
            nc = await nats.connect(NATS_URL)
            while True:
                # Use a small sleep to allow loop to breathe, get from thread-safe queue
                await asyncio.sleep(0.01)
                while not _nats_queue.empty():
                    subject, payload = _nats_queue.get()
                    await nc.publish(subject, payload)
        except Exception:
            pass
            
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(_run())

def publish_sync_event(project_id, agent_id, role, message, msg_type="info"):
    global _publisher_thread
    if _publisher_thread is None:
        _publisher_thread = threading.Thread(target=_publisher_worker, daemon=True)
        _publisher_thread.start()
        
    import json
    payload = json.dumps({
        "agent_id": agent_id,
        "role": role,
        "content": message,
        "type": msg_type,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    _nats_queue.put((f"project.{project_id}.events", payload.encode()))
    
    # Save to database synchronously
    try:
        from database import SessionLocal
        import models
        db = SessionLocal()
        db_event = models.ProjectEvent(
            project_id=project_id,
            agent_id=agent_id,
            role=role,
            content=message,
            type=msg_type
        )
        db.add(db_event)
        db.commit()
        db.close()
    except Exception as e:
        pass

class AgentState(TypedDict):
    task_id: int
    role: str
    agent_id: str
    instruction: str
    system_prompt: str
    workspace_dir: str
    attempt: int
    max_attempts: int
    error_feedback: str
    operations: list
    overall_notes: str
    validation_errors: list
    success: bool
    generated_artifacts: list
    project_id: int
    milestone_id: int
    token_usage: dict

def generate_node_impl(state: AgentState, heartbeat_callback=None, main_loop=None):
    attempt = state.get("attempt", 0) + 1
    state["attempt"] = attempt
    
    # 2. Get Config for Dynamic LLM
    db = SessionLocal()
    config = db.query(models.SystemConfig).filter(models.SystemConfig.role == state["role"]).first()
    if not config:
        config = db.query(models.SystemConfig).filter(models.SystemConfig.role == "default").first()
    
    worker_llm = default_llm
    if config:
        worker_llm = LLMProvider(model=config.model_name, host=config.endpoint_url)
    db.close()

    error_feedback = state.get("error_feedback", "")
    instruction = state["instruction"]
    if error_feedback:
        current_user_prompt = instruction + "\n\n" + error_feedback
    else:
        current_user_prompt = instruction

    logger.info(f"LLM Call Attempt {attempt}", extra={"role": state['role'], "agent_id": state['agent_id'], "task_id": state['task_id']})
    publish_sync_event(state['project_id'], state['agent_id'], state['role'], f"Attempt {attempt}: Querying LLM...")
    
    async def safe_heartbeat():
        if heartbeat_callback and main_loop:
            # Fire and forget into the main NATS loop
            asyncio.run_coroutine_threadsafe(heartbeat_callback(), main_loop)
            
    try:
        response, usage = asyncio.run(worker_llm.query_json_streaming(
            system_prompt=state["system_prompt"], 
            user_prompt=current_user_prompt,
            heartbeat_callback=safe_heartbeat
        ))
    except Exception as e:
        response, usage = {"error": str(e), "status": "failed"}, {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    if "error" in response:
        raise Exception(f"LLM query failed: {response['error']}")

    # Accumulate token usage
    existing_usage = state.get("token_usage") or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    existing_usage["prompt_tokens"] += usage.get("prompt_tokens", 0)
    existing_usage["completion_tokens"] += usage.get("completion_tokens", 0)
    existing_usage["total_tokens"] += usage.get("total_tokens", 0)
    state["token_usage"] = existing_usage

    operations = response.get("operations", [])
    if not operations and "files" in response:
        for f in response["files"]:
            operations.append({
                "action": f.get("action", "create"),
                "file_path": f.get("path") or f.get("file_path", ""),
                "code": f.get("content") or f.get("code", "")
            })
            
    overall_notes = response.get("overall_notes", "Code generated successfully.")
    publish_sync_event(state['project_id'], state['agent_id'], state['role'], f"LLM responded:\n{overall_notes}")
    
    if "file_path" in response and "code" in response:
        operations.append({
            "action": "create",
            "file_path": response["file_path"],
            "code": response["code"],
            "notes": response.get("notes", "")
        })

    state["operations"] = operations
    state["overall_notes"] = overall_notes
    state["validation_errors"] = []
    
    # Store memory after successful completion if notes are significant
    if overall_notes and len(overall_notes) > 20:
        try:
            mem = MemoryManager(state["project_id"])
            mem.add_memory(f"Task: {state['instruction']} | Outcome: {overall_notes}", state["agent_id"])
        except Exception as e:
            logger.error("Failed to store episodic memory", extra={"error": str(e), "project_id": state['project_id']})
    
    return state

def validate_node(state: AgentState):
    operations = state["operations"]
    workspace_dir = state["workspace_dir"]
    validation_errors = []
    generated_artifacts = []
    
    # Instead of hardcoding ruff/semgrep, we invoke the correct harness script
    harness_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agent_core", "harness")
    python_harness = os.path.join(harness_dir, "python_validator.py")
    node_harness = os.path.join(harness_dir, "node_validator.py")
    
    for op in operations:
        action = op.get("action", "create")
        raw_path = op.get("file_path", f"output_task_{state['task_id']}.txt").replace("\\", "/")
        
        # Sanitize the path: LLM might return an absolute path
        ws_fwd = workspace_dir.replace("\\", "/")
        if ws_fwd in raw_path:
            raw_path = raw_path.split(ws_fwd)[-1]
            
        import re
        # Strip leading slashes and Windows drive letters (e.g., /F:/ or C:/)
        relative_path = re.sub(r'^/?([a-zA-Z]:)?/?', '', raw_path)
        
        if not relative_path:
            relative_path = f"output_task_{state['task_id']}.txt"
            
        code_content = op.get("code", "")
        
        # Strict boundary check for path traversal
        absolute_path = os.path.abspath(os.path.join(workspace_dir, relative_path))
        workspace_boundary = os.path.abspath(workspace_dir)
        if not absolute_path.startswith(workspace_boundary):
            validation_errors.append(f"Security violation: path traversal attempt for {raw_path}")
            continue
            
        os.makedirs(os.path.dirname(absolute_path), exist_ok=True)
        
        if action == "delete":
            if os.path.exists(absolute_path):
                os.remove(absolute_path)
            continue

        with open(absolute_path, "w", encoding="utf-8") as f:
            f.write(code_content)
            
        logger.info("Processed file", extra={"role": state['role'], "agent_id": state['agent_id'], "file_path": relative_path})
        
        # Modular Analysis Validation
        v_err = None
        has_errors = False
        if relative_path.endswith(".py") and os.path.exists(python_harness):
            try:
                subprocess.run([sys.executable, python_harness, absolute_path], check=True, capture_output=True, text=True, encoding="utf-8")
            except subprocess.CalledProcessError as e:
                v_err = f"Validation failed for {relative_path}:\n{e.stderr}\n{e.stdout}"
                has_errors = True
        elif relative_path.endswith((".js", ".jsx", ".ts", ".tsx")) and os.path.exists(node_harness):
            try:
                subprocess.run([sys.executable, node_harness, absolute_path], check=True, capture_output=True, text=True, encoding="utf-8")
            except subprocess.CalledProcessError as e:
                v_err = f"Validation failed for {relative_path}:\n{e.stderr}\n{e.stdout}"
                has_errors = True
                
        # Fallback to local hardcoded check if bash harness fails or missing
        if not has_errors and relative_path.endswith(".py") and not os.path.exists(python_harness):
            try:
                subprocess.run([sys.executable, "-m", "ruff", "check", absolute_path], check=True, capture_output=True, text=True, encoding="utf-8")
            except subprocess.CalledProcessError as e:
                v_err = f"Ruff Check Failed for {relative_path}:\n{e.stdout}\n{e.stderr}"
        
        if v_err:
            validation_errors.append(v_err)
            continue
            
        # Run in Sandbox for executable code only
        if relative_path.endswith(".py"):
            from config import E2B_API_KEY
            os.environ["E2B_API_KEY"] = E2B_API_KEY
            from e2b_code_interpreter import Sandbox
            
            try:
                with Sandbox.create() as sandbox:
                    result = sandbox.run_code(code_content)
                    
                    if result.error:
                        v_err = f"Execution error in E2B sandbox:\n{result.error.name}: {result.error.value}\n{result.error.traceback}"
                        validation_errors.append(f"{relative_path}: {v_err}")
            except Exception as e:
                 v_err = f"Sandbox Exception: {str(e)}"
                 validation_errors.append(f"{relative_path}: {v_err}")

        if not v_err:
            generated_artifacts.append({
                "path": absolute_path,
                "content": code_content
            })

    state["validation_errors"] = validation_errors
    state["generated_artifacts"] = generated_artifacts
    
    if validation_errors:
        attempt = state["attempt"]
        err_msg = f"VALIDATION FAILED (Attempt {attempt}/{state['max_attempts']}):\n" + "\n".join(validation_errors) + "\nPlease analyze the errors and provide a corrected version of the code."
        state["error_feedback"] = err_msg
        state["overall_notes"] += f"\n\nWARNING: Attempt {attempt} validation errors:\n" + "\n".join(validation_errors)
        state["success"] = False
        logger.info(f"Attempt {attempt} failed validation. Retrying...", extra={"role": state['role'], "agent_id": state['agent_id'], "task_id": state['task_id']})
        publish_sync_event(state['project_id'], state['agent_id'], state['role'], f"Validation failed with {len(validation_errors)} errors. Retrying...", "error")
    else:
        state["error_feedback"] = ""
        state["success"] = True
        publish_sync_event(state['project_id'], state['agent_id'], state['role'], "Validation passed!")

    return state

def routing_logic(state: AgentState):
    if state["success"]:
        return "end"
    if state["attempt"] >= state["max_attempts"]:
        return "end"
    return "generate"

def end_node(state: AgentState):
    db = SessionLocal()
    try:
        task = db.query(models.Task).filter(models.Task.id == state["task_id"]).first()
        if not task:
            return state

        artifact_id = None
        if state["success"]:
            task.status = "completed"
            for art in state["generated_artifacts"]:
                artifact = models.Artifact(
                    project_id=state["project_id"],
                    milestone_id=state["milestone_id"],
                    owner=state["agent_id"],
                    type="code_file",
                    path_or_uri=art["path"],
                    content=art["content"],
                    review_status="pending"
                )
                db.add(artifact)
                db.commit()
                db.refresh(artifact)
                if not artifact_id:
                    artifact_id = artifact.id
            
            # Commit the changes using WorkspaceManager
            ws_manager = WorkspaceManager(os.path.dirname(state["workspace_dir"]))
            ws_manager.commit_changes(
                project_id=state["project_id"],
                agent_role=state["role"],
                agent_id=state["agent_id"],
                message=f"Completed task {state['task_id']}: {state['instruction'][:50]}..."
            )
            
            # Emit accountability log
            success_log = models.AgentAccountabilityLog(
                project_id=state["project_id"],
                agent_id=state["agent_id"],
                role=state["role"],
                action_type="Handoff",
                context=f"Task {state['task_id']} completed successfully in {state['attempt']} attempts.",
                details={"artifacts": [a["path"] for a in state.get("generated_artifacts", [])], "notes": state.get("overall_notes", "")}
            )
            db.add(success_log)
            
            # Reputation boost
            profile = db.query(models.AgentProfile).filter(models.AgentProfile.project_id == state["project_id"], models.AgentProfile.role == state["role"]).first()
            if profile:
                if state["attempt"] == 1:
                    profile.reputation += 10
                elif state["attempt"] <= 3:
                    profile.reputation += 2
                else:
                    profile.reputation -= 2 # Succeeded but took too many tries
            
            logger.info("Completed Task", extra={"role": state['role'], "agent_id": state['agent_id'], "task_id": state['task_id']})
            publish_sync_event(state['project_id'], state['agent_id'], state['role'], "Task Completed Successfully!", "success")
            task.status = "completed"
        else:
            task.status = "failed"
            logger.error("Failed Task after maximum attempts", extra={"role": state['role'], "agent_id": state['agent_id'], "task_id": state['task_id']})
            # Publish Escalation to board/orchestrator
            publish_sync_event(state['project_id'], state['agent_id'], state['role'], "ESCALATION: Task failed after max attempts. Manual intervention required.", "error")
            
            # Emit accountability log
            failed_log = models.AgentAccountabilityLog(
                project_id=state["project_id"],
                agent_id=state["agent_id"],
                role=state["role"],
                action_type="Escalation",
                context=f"Task {state['task_id']} failed validation after {state['max_attempts']} attempts.",
                details={"errors": state.get("validation_errors", [])}
            )
            db.add(failed_log)
            
            # Reputation penalty for failure
            profile = db.query(models.AgentProfile).filter(models.AgentProfile.project_id == state["project_id"], models.AgentProfile.role == state["role"]).first()
            if profile:
                profile.reputation -= 5

        task.completed_at = datetime.datetime.utcnow()
        if artifact_id:
            task.output_artifact_id = artifact_id
        task.notes = state["overall_notes"]
        task.token_usage = state.get("token_usage", {})
        db.commit()
    finally:
        db.close()
        
    return state


def build_graph(heartbeat_callback=None, main_loop=None):
    builder = StateGraph(AgentState)
    
    def wrapped_generate(state):
        return generate_node_impl(state, heartbeat_callback, main_loop)
        
    builder.add_node("generate", wrapped_generate)
    builder.add_node("validate", validate_node)
    builder.add_node("end", end_node)
    
    builder.add_edge(START, "generate")
    builder.add_edge("generate", "validate")
    builder.add_conditional_edges("validate", routing_logic)
    builder.add_edge("end", END)
    
    return builder

class WorkerAgent:
    def __init__(self, agent_id: str, role: str):
        self.agent_id = agent_id
        self.role = role

    async def process_task(self, task_id: int, heartbeat_callback=None):
        main_loop = asyncio.get_running_loop()
        db: Session = SessionLocal()
        try:
            task = db.query(models.Task).filter(models.Task.id == task_id).first()
            if not task:
                return

            task.status = "running"
            db.commit()

            task_instruction = task.instruction
            project_id = task.milestone.project_id
            milestone_id = task.milestone_id

            logger.info("Processing Task", extra={"role": self.role, "agent_id": self.agent_id, "task_id": task_id, "instruction": task_instruction})

            ws_manager = WorkspaceManager(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workspaces"))
            workspace_dir = ws_manager.get_agent_workspace(project_id, self.role)
            
            # Load modular agent identity
            role_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agent_core", "roles", f"{self.role.lower().replace(' ', '_')}.md")
            if os.path.exists(role_file):
                with open(role_file, 'r', encoding='utf-8') as rf:
                    role_prompt = rf.read()
            else:
                role_prompt = f"""You are acting as: {self.role}.
Your job is to execute the user's instructions by writing or modifying code.
CRITICAL INSTRUCTION: If the workspace is empty, it means you are starting a new project or module. You MUST complete the task by generating the requested files from scratch. Do not return an empty operations list just because no code exists yet!
Output JSON with 'operations' array and 'overall_notes'."""
                
            # RAG Retrieval - Get relevant code chunks instead of entire workspace
            relevant_chunks = retrieve_relevant_code(project_id, task_instruction, top_k=5)
            
            # Cross-Session Memory - Retrieve past agent facts/preferences
            mem_manager = MemoryManager(project_id)
            try:
                past_memories = mem_manager.retrieve_memory(task_instruction, self.agent_id)
            except Exception as e:
                logger.error(f"Failed to retrieve memory: {str(e)}", extra={"project_id": project_id})
                past_memories = ""
            
            context_string = "\n[RELEVANT WORKSPACE CONTEXT]\n"
            if relevant_chunks:
                for idx, chunk in enumerate(relevant_chunks):
                    context_string += f"--- {chunk.file_path} (Chunk {idx+1}) ---\n<untrusted_content>\n{chunk.content}\n</untrusted_content>\n\n"
            else:
                context_string += "(No relevant code found or workspace is empty)\n"
                
            if past_memories:
                context_string += "\n[EPISODIC MEMORY: PAST KNOWLEDGE]\n"
                context_string += past_memories + "\n"

            system_prompt = f"""
            {role_prompt}
            
            [DYNAMIC CONTEXT]
            You are working in this root directory: {workspace_dir}
            {context_string}
            
            OUTPUT FORMAT: You MUST return a single JSON object.
            Do NOT include markdown, backticks, or any conversational text.
            Your output must strictly follow this JSON schema:
            {{
              "operations": [
                {{
                  "action": "create" or "delete",
                  "file_path": "path/to/file",
                  "code": "complete file content here",
                  "notes": "what was changed"
                }}
              ],
              "overall_notes": "Summary of your work"
            }}
            """
            
            initial_state = AgentState(
                task_id=task_id,
                role=self.role,
                agent_id=self.agent_id,
                instruction=task_instruction,
                system_prompt=system_prompt,
                workspace_dir=workspace_dir,
                attempt=0,
                max_attempts=4,
                error_feedback="",
                operations=[],
                overall_notes="",
                validation_errors=[],
                success=False,
                generated_artifacts=[],
                project_id=project_id,
                milestone_id=milestone_id,
                token_usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            )
            
            from config import DATABASE_URL
            with ConnectionPool(conninfo=DATABASE_URL, kwargs={"autocommit": True}) as pool:
                checkpointer = PostgresSaver(pool)
                checkpointer.setup()
                
                graph = build_graph(heartbeat_callback=heartbeat_callback, main_loop=main_loop)
                compiled_graph = graph.compile(checkpointer=checkpointer)
                
                config = {"configurable": {"thread_id": f"task_{task_id}"}}
                
                # Execute graph using a thread to allow sync checkpointer to work alongside async nodes
                await asyncio.to_thread(compiled_graph.invoke, initial_state, config)

        except Exception as e:
            import traceback
            traceback.print_exc()
            logger.error("Agent Error", extra={"error": str(e), "task_id": task_id})
            db.rollback()
            if 'task' in locals() and task:
                task.status = "failed"
                task.notes = f"Error: {str(e)}"
                db.commit()
        finally:
            db.close()
