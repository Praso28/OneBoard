# OneBoard — Production Documentation

> Last updated: 2026-06-26 | Status: Pre-production hardening

---

## Table of Contents
1. [System Architecture](#1-system-architecture)
2. [Tech Stack & Dependencies](#2-tech-stack--dependencies)
3. [Environment Setup](#3-environment-setup)
4. [Running the Stack](#4-running-the-stack)
5. [State Machine](#5-state-machine)
6. [Model Configuration (H200)](#6-model-configuration-h200)
7. [Agent Roles & Responsibilities](#7-agent-roles--responsibilities)
8. [Known Issues & Fixes Pending](#8-known-issues--fixes-pending)
9. [API Reference](#9-api-reference)
10. [File Map](#10-file-map)

---

## 1. System Architecture

```
+------------------------------------------------------------------+
|                         ONEBOARD STACK                           |
|                                                                  |
|  [React Frontend] --HTTP--> [FastAPI Backend :8000]              |
|         |                          |                             |
|         +--WS---------------------->                             |
|                                    |                             |
|                           +--------+---------+                  |
|                           |  NATS JetStream  |                  |
|                           |   :4222 / :8222  |                  |
|                           +--------+---------+                  |
|                                    |  tasks.{role}              |
|                    +---------------+----------------+           |
|                    v               v                v           |
|            [Worker: SE]   [Worker: QA]  [Worker: Researcher]   |
|            (LangGraph)    (LangGraph)   (LangGraph)            |
|                    |               |                |           |
|                    +---------------+----------------+           |
|                                    |  project.{id}.events       |
|                                    v                             |
|                           [PostgreSQL :5432]                     |
|                           [Qdrant      :6333]                    |
|                           [Ollama      :9000]  <- H200           |
+------------------------------------------------------------------+
```

Key principles:
- **Backend** (main.py) is a thin API + WebSocket relay. It never runs LLM tasks directly.
- **Workers** (worker_service.py --role ROLE) are fully decoupled. Each is a standalone Python process.
- **NATS JetStream** provides at-least-once delivery for task dispatch (tasks.* stream).
- **Qdrant** stores agent episodic memories via mem0.
- **Ollama** (on H200 host at OLLAMA_HOST) serves all LLM inference.

---

## 2. Tech Stack & Dependencies

### Backend (backend/requirements.txt)
| Package | Purpose |
|---|---|
| fastapi + uvicorn | API server + WebSocket relay |
| sqlalchemy + psycopg2-binary | PostgreSQL ORM + driver |
| nats-py | NATS JetStream client |
| ollama | Ollama Python SDK |
| langgraph + langgraph-checkpoint-postgres | Agent state machine + checkpointing |
| psycopg_pool | Connection pool for LangGraph checkpointer |
| mem0ai + qdrant-client | Episodic agent memory via Qdrant |
| e2b-code-interpreter | Sandboxed code execution |
| alembic | Database migrations |
| python-dotenv | Env var loading from .env |

### Infrastructure (Docker)
| Service | Image | Port |
|---|---|---|
| PostgreSQL | ankane/pgvector:latest | 5432 |
| NATS | nats:alpine + JetStream | 4222, 8222 |
| Qdrant | qdrant/qdrant:latest | 6333 |

---

## 3. Environment Setup

### 3.1 Required .env File
Create backend/.env (copy from backend/.env.example):

```
DATABASE_URL=postgresql://oneboard:oneboard_password@localhost:5432/oneboard_v2
NATS_URL=nats://localhost:4222
OLLAMA_HOST=http://10.1.1.15:9000
OLLAMA_MODEL=llama3.1:8b
QDRANT_URL=http://localhost:6333
E2B_API_KEY=your_e2b_api_key_here
EMBEDDING_MODEL=bge-m3
EMBEDDING_DIMS=1024
```

NEVER commit .env to version control. DATABASE_URL contains credentials.

### 3.2 Frontend API URL
frontend/src/services/api.js line 1:
  export const API_BASE_URL = 'http://localhost:8000';
Change this for production. WebSocket URL is derived automatically.

### 3.3 First-Time DB Setup
```
cd backend
alembic upgrade head
python -c "from database import SessionLocal, seed_default_configs; db = SessionLocal(); seed_default_configs(db); db.close()"
```

CRITICAL: The seed_default_configs call is mandatory. Without it the system_configs
table is empty and all agents use the wrong default model/host.

---

## 4. Running the Stack

### 4.1 Quick Start (Windows)
```
start_local.bat
```

### 4.2 Manual Startup
```
# 1. Infrastructure
docker-compose up -d postgres nats qdrant

# 2. Backend API
cd backend && source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000

# 3. Workers (one per role)
python worker_service.py --role "Software Engineer"
python worker_service.py --role "QA Engineer"
python worker_service.py --role "Researcher"
python worker_service.py --role "Generalist"

# 4. Frontend
cd frontend && npm start
```

### 4.3 Available Worker Roles
Must match keys in config.ROLE_MODEL_MAP exactly:
Discovery, Strategy, Auditor, Orchestrator, Architect,
Software Engineer, Backend Developer, Frontend Developer,
QA Engineer, Researcher, Generalist

---

## 5. State Machine

draft -> planning -> approved -> executing -> completed

- draft/planning: DiscoveryChat is shown. Agents gather scope.
- approved: POST /projects/{id}/strategy_audit runs Strategy+Auditor agents.
             POST /projects/{id}/plan runs PlannerAgent, creates milestones+tasks.
- executing: Workers process tasks via NATS.
- Refine (back-cycle): POST /projects/{id}/refine resets to draft.

UI Phase Logic (ProjectView.jsx):
  status === 'draft' OR 'planning'  ->  Shows DiscoveryChat
  all other statuses                ->  Shows execution workspace

---

## 6. Model Configuration (H200)

config.py ROLE_MODEL_MAP:
  Discovery:         llama3.3:70b-instruct-q8_0
  Strategy:          qwen3:72b-q8_0
  Auditor:           deepseek-r1:70b
  Orchestrator:      llama3.3:70b-instruct-q8_0
  Architect:         qwen3:72b-q8_0
  Software Engineer: qwen3-coder-next
  Backend Developer: qwen3-coder-next
  Frontend Developer:qwen3-coder-next
  QA Engineer:       qwen3-coder-next
  Researcher:        deepseek-r1:70b
  Generalist:        llama3.3:70b-instruct-q8_0

DeepSeek models: <think>...</think> tags auto-stripped by llm.py._extract_content()
                 num_predict set to -1 (unlimited) to prevent truncated output.
Context window: num_ctx=16384 for all queries.
Runtime model changes: Use the Model Settings modal in Dashboard UI.

---

## 7. Agent Roles & Responsibilities

| Agent         | File                   | Trigger                           | Output                             |
|---------------|------------------------|-----------------------------------|------------------------------------|
| DiscoveryAgent| agents/discovery.py    | POST /projects/{id}/discovery     | Clarifying questions + scope report|
| StrategyAgent | agents/strategy.py     | POST /projects/{id}/strategy_audit| architecture_document artifact     |
| AuditorAgent  | agents/auditor.py      | same as above                     | audit_report artifact              |
| PlannerAgent  | agents/planner.py      | POST /projects/{id}/plan          | Milestones + Tasks in DB           |
| WorkerAgent   | agents/worker.py       | NATS tasks.{role} message         | Code files + artifacts in DB       |

LangGraph flow inside WorkerAgent:
  START -> generate_node -> validate_node -> [retry?] -> end_node -> END
                                 ^______________|  (max 3 retries)

---

## 8. Known Issues & Fixes Pending

> [!NOTE]
> All Critical P0 bugs have been resolved in the latest hardening pass.

### 🟠 High (Performance / Edge Cases)
| # | Location | Issue |
|---|---|---|
| 1 | `agents/worker.py:386-390` | `retrieve_relevant_code()` and `MemoryManager()` blocking calls inside `async process_task` |
| 2 | `workspace_manager.py:25-26` | `subprocess.run` without `text=True` → `e.stderr` is bytes, not str → garbled error logs |
| 3 | `agents/worker.py:117` | `os.environ["LANGCHAIN_PROJECT"]` mutated from concurrent threads — race condition |

MEDIUM (cleanup):
11. orchestrator.py - import time unused; get_logger imported twice
12. main.py         - import nats and import asyncio duplicated at top
13. agents/worker.py - new NATS connection per event; no pooling (connection churn)
14. rag_pipeline.py  - import json/math inside loops; should be top-level

---

## 9. API Reference

### Projects
POST   /projects/                     Create project
GET    /projects/                     List all projects
GET    /projects/{id}                 Get project
DELETE /projects/{id}                 Delete project + workspace
GET    /projects/{id}/dashboard       Full snapshot (project+constitution+milestones+tasks)
POST   /projects/{id}/discovery       Send message to DiscoveryAgent
POST   /projects/{id}/strategy_audit  Run StrategyAgent + AuditorAgent (blocking, ~minutes)
POST   /projects/{id}/plan            Run PlannerAgent -> milestones + task dispatch
POST   /projects/{id}/refine          Reset to draft for re-scoping
GET    /projects/{id}/milestones      List milestones
GET    /projects/{id}/artifacts       List artifacts
GET    /projects/{id}/events          Event history (last 50)
GET    /projects/{id}/export          Download workspace as ZIP

### Constitutions
POST   /constitutions/                Create constitution from discovery report
POST   /constitutions/{id}/approve    Approve -> project status = approved

### Milestones & Tasks
POST   /milestones/                   Create milestone
POST   /milestones/{id}/approve       Activate milestone, generate tasks
GET    /milestones/{id}/tasks         List tasks
POST   /tasks/                        Manually dispatch task

### Artifacts
GET    /artifacts/{id}                Get artifact
POST   /artifacts/{id}/review         Approve or reject (rejected -> new fix task dispatched)

### Config & Models
GET    /config                        Get all role->model configs
POST   /config                        Update role config
GET    /config/models                 List available Ollama models
POST   /config/pull                   Pull new model from Ollama

### Real-Time
WS     /ws/project/{id}              Live agent event stream (NATS relay)

---

## 10. File Map

OneBoard/
+-- docker-compose.yml          # Postgres, NATS, Qdrant services
+-- start_local.bat             # One-click dev startup (Windows)
+-- README.md                   # This file
|
+-- backend/
|   +-- main.py                 # FastAPI app, all routes, WebSocket manager
|   +-- orchestrator.py         # NATS dispatch + nats_worker_loop
|   +-- worker_service.py       # Standalone worker entrypoint (--role arg)
|   +-- config.py               # All env vars + ROLE_MODEL_MAP
|   +-- database.py             # SQLAlchemy engine + session + seeding
|   +-- models.py               # All ORM table definitions
|   +-- schemas.py              # Pydantic request/response schemas
|   +-- llm.py                  # LLMProvider: Ollama client wrapper
|   +-- memory_manager.py       # Qdrant/mem0 episodic memory wrapper
|   +-- rag_pipeline.py         # Code chunk ingestion + retrieval
|   +-- workspace_manager.py    # Git-backed project workspace operations
|   +-- logger.py               # Structured JSON logger
|   +-- .env.example            # Template for required env vars
|   +-- requirements.txt        # Python dependencies
|   +-- Dockerfile              # Backend container definition
|   +-- agents/
|       +-- discovery.py        # DiscoveryAgent
|       +-- planner.py          # PlannerAgent
|       +-- strategy.py         # StrategyAgent
|       +-- auditor.py          # AuditorAgent
|       +-- worker.py           # WorkerAgent (LangGraph loop)
|       +-- langgraph_worker.py # !! DEAD FILE - delete before production !!
|
+-- frontend/
    +-- src/
    |   +-- services/
    |   |   +-- api.js          # All API fetch wrappers (use these, not raw axios)
    |   +-- pages/
    |   |   +-- Dashboard.jsx   # Project list + settings
    |   |   +-- ProjectView.jsx # Main project workspace
    |   +-- components/
    |       +-- AgentFeed.jsx       # Live WS event feed
    |       +-- ArtifactBrowser.jsx # Artifact list with review
    |       +-- ConstitutionView.jsx# Constitution display
    |       +-- DiscoveryChat.jsx   # Discovery + approval flow
    |       +-- MilestonePanel.jsx  # Milestone status
    |       +-- ModelSettings.jsx   # Role->model mapping UI
    |       +-- TaskCreator.jsx     # Manual task dispatch
    +-- Dockerfile
    +-- package.json
