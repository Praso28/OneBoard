# OneBoard Backend (Production Ready)

This is the central orchestration and state management backend for OneBoard. It has been significantly upgraded from the MVP to support production-scale workloads.

## Key Architectural Changes
1. **Event Bus Decoupling:** Replaced local multiprocessing with NATS JetStream. Workers are now fully decoupled and can be run in standalone containers or across different machines.
2. **Qdrant Vector Database:** Integrated local/remote Qdrant for managing agent memories via Mem0, ensuring long-term context retention across complex projects.
3. **DeepSeek Integration:** Implemented custom streaming parsers to automatically strip `<think>` tags and handle model context parameters specifically for DeepSeek models like `deepseek-r1`.
4. **State Machine Enforcement:** The project lifecycle is strictly enforced: Discovery -> Constitution -> Strategy & Audit -> Planning -> Execution.

## Running the Backend

Ensure `docker-compose up -d postgres nats qdrant` is running.

```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

## Running Workers

Workers are now independent services. Run them by specifying the role they should fulfill:

```bash
python worker_service.py --role software_engineer
python worker_service.py --role qa_engineer
python worker_service.py --role discovery
```
