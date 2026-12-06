# OneBoard

[![CI](https://github.com/Praso28/OneBoard/actions/workflows/ci.yml/badge.svg)](https://github.com/Praso28/OneBoard/actions/workflows/ci.yml)
[![Project page](https://img.shields.io/badge/project-page-58a6ff)](https://praso28.github.io/OneBoard/)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Ollama](https://img.shields.io/badge/LLM-Ollama%20(local)-black)

**OneBoard is an autonomous multi-agent framework that takes a project from a one-line goal to working code, milestone by milestone, with a human board approving every step that matters.** All model calls go to a local LLM through [Ollama](https://ollama.com), so nothing leaves your machine.

**[Project page →](https://praso28.github.io/OneBoard/)**

## How it works

```mermaid
flowchart LR
    B([Board]) -->|goal| D[Discovery agent]
    D -->|clarifying questions| B
    D -->|scope report| C[Constitution]
    C -->|approval gate 1| P[Planner agent]
    P -->|milestone + tasks| O[Orchestrator queue]
    O --> W1[Backend Developer]
    O --> W2[Frontend Developer]
    O --> W3[Database Engineer / ...]
    W1 & W2 & W3 -->|files| A[(Workspace + artifacts)]
    A -->|approval gate 2: artifact review| B
    B -->|reject + feedback| O
    A -->|milestone complete| P
    P -->|next milestone as draft| G{{approval gate 3}}
    G --> B
```

1. **Discovery.** The discovery agent grills the board's goal for up to three rounds of questions, then writes a scope report (objective, scope, out of scope, assumptions, constraints, risks).
2. **Constitution and approval.** The scope becomes a project constitution. No agent writes code until the board ratifies it.
3. **Milestone-driven planning.** The planner turns the constitution into a milestone with completion criteria and 2 to 3 concrete coding tasks, each assigned to a role.
4. **Execution.** A background orchestrator runs each task with a worker agent for that role. Workers see the current workspace, write one file per task, and get their output syntax-checked (Python, JSON, JavaScript). Broken output goes back to the agent with the error, up to two retries.
5. **Review.** The board approves or rejects each artifact. A rejection spawns a fix task carrying the feedback. When every artifact in a milestone is approved, the planner drafts the next milestone, which stays in draft until the board approves it.

### What's in the box

| Capability | Where |
| --- | --- |
| Multi-agent pipeline: discovery, planner, role-specific workers | [`backend/agents/`](backend/agents) |
| Milestone-driven workflow with draft → active → completed states | [`backend/main.py`](backend/main.py) |
| Approval checkpoints: constitution, artifact review, next milestone | [`backend/main.py`](backend/main.py) |
| Configurable agent roles: per-role model, standing instructions and allowed file types | [`backend/roles.json`](backend/roles.json) |
| Persistent organisational memory: projects, discovery history, constitutions, milestones, tasks and reviewed artifacts in SQL, reused as context in later cycles | [`backend/models.py`](backend/models.py) |
| Local LLM orchestration via Ollama, with record and replay for offline runs | [`backend/llm.py`](backend/llm.py) |
| Workspace sandboxing: agents can't write outside their project folder | [`backend/workspace.py`](backend/workspace.py) |
| React dashboard: intake chat, constitution, milestones, task board, artifact review, zip export | [`frontend/`](frontend) |

## Quick start

### Docker (recommended)

```bash
docker compose up -d
docker compose exec ollama ollama pull gemma4:latest   # or any model you set in OLLAMA_MODEL
```

Open http://localhost:5173. The API is on http://localhost:8000 (interactive docs at `/docs`).

### Local development

Requires Python 3.11+, Node 20+ and a running Ollama.

```bash
ollama pull gemma4:latest

cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn main:app --reload           # http://localhost:8000

cd ../frontend
npm ci
npm run dev                         # http://localhost:5173
```

## Configuration

All settings are environment variables (see [`.env.example`](.env.example)).

| Variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server |
| `OLLAMA_MODEL` | `gemma4:latest` | Default model for every agent |
| `DATABASE_URL` | `sqlite:///backend/oneboard.db` | Any SQLAlchemy URL |
| `WORKSPACES_DIR` | `./workspaces` | Where agents write project files |
| `ROLES_FILE` | `backend/roles.json` | Agent role definitions |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Allowed UI origins |
| `LLM_RECORD_PATH` | unset | Append every LLM exchange to this JSONL file |
| `LLM_REPLAY_PATH` | unset | Serve LLM replies from a recording instead of Ollama |
| `VITE_API_URL` | `http://localhost:8000` | API base URL baked into the frontend build |

### Agent roles

Roles are plain JSON. Give a role its own model (for example a coder model for engineers and a smaller one for docs), standing instructions, and the file types it may write:

```json
{
  "roles": {
    "Backend Developer": {
      "model": "qwen2.5-coder:14b",
      "instructions": "Prefer small, testable modules.",
      "allowed_extensions": [".py", ".toml", ".md"]
    }
  }
}
```

The planner is told which roles exist. Tasks for unknown roles fall back to `default`.

## Tests

```bash
cd backend
pytest -q          # 28 tests, no Ollama needed
ruff check . ../scripts
```

The suite drives the whole lifecycle through the HTTP API with a scripted LLM: discovery, ratification, planning, background execution, role policy, path-traversal refusal, syntax-error retries, rejection loops, milestone completion and export. CI runs it on every push along with the frontend lint and build and a Docker build with an API health check.

## Recording a demo

The [project page](https://praso28.github.io/OneBoard/) can replay a recorded run alongside the overview. To record one against your local model:

```bash
OLLAMA_MODEL=gemma4:latest python scripts/record_demo.py "Build a habit tracker web app"
```

This writes `docs/demo/run.json`. Push it and the Pages workflow republishes the site with a replay section. Without it, the page shows only the overview.

## API

| Method | Path | What it does |
| --- | --- | --- |
| `POST` | `/projects/` | Create a project from a goal |
| `POST` | `/projects/{id}/discovery` | Send a board message to the discovery agent |
| `POST` | `/constitutions/` | Draft a constitution |
| `POST` | `/constitutions/{id}/approve` | **Gate:** ratify the constitution |
| `POST` | `/projects/{id}/plan` | Plan the first milestone and dispatch its tasks |
| `POST` | `/milestones/{id}/approve` | **Gate:** activate a draft milestone and dispatch its tasks |
| `POST` | `/tasks/` | Add a task to the active milestone |
| `POST` | `/artifacts/{id}/review` | **Gate:** approve or reject an artifact |
| `GET` | `/projects/{id}/dashboard` | Project, constitution, milestones and active tasks |
| `GET` | `/projects/{id}/export` | Download the workspace as a zip |
| `GET` | `/health`, `/roles` | Liveness and configured roles |

## Project layout

```
backend/        FastAPI app, agents, orchestrator, models, tests
frontend/       React + Vite + Tailwind dashboard
scripts/        Demo recorder and Ollama smoke checks
docs/           GitHub Pages demo and the design specification
```

## Design documents

- [Runtime specification](docs/spec/runtime-specification.md): the full design, including roles, governance and data model.
- [Lifecycle protocol](docs/spec/lifecycle-protocol.md): the phase-by-phase process the runtime follows.

## Status and limits

OneBoard is a working MVP. The orchestrator runs one task at a time in-process, the board is a single user with no authentication, and the discovery and audit phases from the spec are partly implemented (there is no separate strategic auditor agent yet). Generated code is syntax-checked, not executed. Run it on a machine you trust.
