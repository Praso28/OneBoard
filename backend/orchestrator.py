import asyncio
import sys
import time
import json

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from agents.worker import WorkerAgent
from logger import get_logger

from logger import get_logger

logger = get_logger("orchestrator")

async def nats_worker_loop(role: str):
    logger.info("Starting NATS worker...", extra={"role": role})
    import nats
    from nats.errors import TimeoutError
    
    from config import NATS_URL
    try:
        nc = await nats.connect(NATS_URL)
        js = nc.jetstream()
        
        # Ensure stream exists
        try:
            await js.add_stream(name="TASKS", subjects=["tasks.*"])
        except Exception:
            pass # Stream probably already exists

        if role == "*":
            subject = "tasks.*"
            durable_name = "worker_global_pool"
        else:
            subject = f"tasks.{role.lower().replace(' ', '_')}"
            durable_name = f"worker_{role.lower().replace(' ', '_')}"

        sub = await js.pull_subscribe(subject, durable=durable_name)
    except Exception as e:
        logger.error("Error creating NATS connection/subscription", extra={"role": role, "error": str(e)})
        return

    from database import SessionLocal
    import models

    while True:
        try:
            msgs = await sub.fetch(1, timeout=5)
            for msg in msgs:
                try:
                    try:
                        data = json.loads(msg.data.decode())
                    except ValueError as ve:
                        logger.error("Invalid JSON message, discarding", extra={"role": role, "error": str(ve)})
                        await msg.ack()
                        continue
                        
                    task_id = data.get("task_id")
                    
                    # Manual DLQ for max_deliver=3
                    delivery_count = msg.metadata.num_delivered if hasattr(msg, 'metadata') and hasattr(msg.metadata, 'num_delivered') else 1
                    if delivery_count > 3:
                        logger.warning("Message exceeded max deliveries, moving to DLQ", extra={"role": role, "task_id": task_id})
                        try:
                            await js.publish("tasks.dlq", msg.data)
                        except Exception:
                            pass
                        await msg.ack()
                        continue
                        
                    logger.info("Received task from NATS", extra={"role": role, "task_id": task_id})
                    
                    db = SessionLocal()
                    task = db.query(models.Task).filter(models.Task.id == task_id).first()
                    
                    if task and task.status == "pending":
                        project = task.milestone.project if task.milestone else None
                        if not project or project.status not in ("approved", "executing"):
                            logger.warning("Project not authorized, discarding task", extra={"task_id": task_id})
                            db.close()
                            await msg.ack()
                            continue
                            
                        task.status = "running"
                        actual_role = task.assigned_agent or role
                        db.commit()
                        db.close()
                        
                        worker_id = f"worker_{actual_role.lower().replace(' ', '_')}"
                        worker = WorkerAgent(agent_id=worker_id, role=actual_role)
                        
                        await worker.process_task(task_id, heartbeat_callback=msg.in_progress)
                        await msg.ack()
                    else:
                        db.close()
                        await msg.ack() # Already processed or not pending
                        
                except Exception as ex:
                    logger.error("Error processing message", extra={"role": role, "error": str(ex)})
                    try:
                        await msg.nak()
                    except Exception:
                        pass
        except TimeoutError:
            pass # Polling timeout, just continue
        except Exception as e:
            logger.error("NATS Error", extra={"role": role, "error": str(e)})
            await asyncio.sleep(5)

_nc = None
_js = None

async def get_nats_client():
    global _nc, _js
    if _nc is None or _nc.is_closed:
        from config import NATS_URL
        import nats
        _nc = await nats.connect(NATS_URL)
        _js = _nc.jetstream()
    return _nc, _js

async def async_dispatch_task(task_id: int, role: str):
    try:
        nc, js = await get_nats_client()
        subject = f"tasks.{role.lower().replace(' ', '_')}"
        
        # Ensure stream exists
        try:
            await js.add_stream(name="TASKS", subjects=["tasks.*"])
        except Exception:
            pass
            
        await js.publish(subject, json.dumps({"task_id": task_id}).encode())
        logger.info("Task dispatched to NATS", extra={"task_id": task_id, "subject": subject})
    except Exception as e:
        logger.error("Failed to dispatch task via NATS", extra={"task_id": task_id, "error": str(e)})


