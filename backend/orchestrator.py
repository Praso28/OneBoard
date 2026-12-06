"""In-process task queue. One background coroutine pulls task ids and runs a worker per task."""

import asyncio
import logging

import models
from agents.worker import WorkerAgent
from database import SessionLocal

log = logging.getLogger("oneboard.orchestrator")

_queue: asyncio.Queue[int] | None = None
_loop: asyncio.AbstractEventLoop | None = None


def run_task(task_id: int) -> None:
    db = SessionLocal()
    try:
        task = db.get(models.Task, task_id)
        if task is None:
            return
        role = task.assigned_agent or "Generalist"
    finally:
        db.close()
    worker = WorkerAgent(agent_id=f"worker_{role.lower().replace(' ', '_')}", role=role)
    worker.process_task(task_id)


async def background_worker() -> None:
    """Run forever, executing queued tasks one at a time. Start it from the app lifespan."""
    global _queue, _loop
    _queue = asyncio.Queue()
    _loop = asyncio.get_running_loop()
    log.info("background worker started")
    while True:
        task_id = await _queue.get()
        try:
            # LLM calls block, so run them off the event loop to keep the API responsive.
            await asyncio.to_thread(run_task, task_id)
        except Exception:
            log.exception("orchestrator error on task %s", task_id)
        finally:
            _queue.task_done()


def dispatch_task(task_id: int) -> None:
    """Queue a task. Safe to call from sync route handlers running in the threadpool."""
    if _queue is None or _loop is None:
        raise RuntimeError("orchestrator is not running")
    _loop.call_soon_threadsafe(_queue.put_nowait, task_id)


def pending() -> int:
    return _queue.qsize() if _queue is not None else 0
