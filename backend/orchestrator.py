import asyncio
import sys

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from agents.worker import WorkerAgent

# Global in-memory queue for v1
task_queue = asyncio.Queue()

async def background_worker():
    print("Background worker started.")
    while True:
        task_id = await task_queue.get()
        print(f"Orchestrator dispatching Task {task_id}")
        
        from database import SessionLocal
        import models
        db = SessionLocal()
        try:
            task = db.query(models.Task).filter(models.Task.id == task_id).first()
            if task:
                role = task.assigned_agent or "Generalist"
                worker_id = f"worker_{role.lower().replace(' ', '_')}"
                worker = WorkerAgent(agent_id=worker_id, role=role)
                await worker.process_task(task_id)
        except Exception as e:
            print(f"Orchestrator Error: {e}")
        finally:
            db.close()
        
        task_queue.task_done()

def dispatch_task(task_id: int):
    """
    Called by the API layer to queue a task manifest.
    """
    task_queue.put_nowait(task_id)
