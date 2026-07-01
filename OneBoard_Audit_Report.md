# Intensive Audit Report: OneBoard Autonomous Project Runtime

## 1. Executive Summary

The OneBoard system is a highly structured, governance-first autonomous project runtime. It successfully implements the core tenets of the "Antigravity Project Specification," moving away from free-form agent chatter towards a disciplined, milestone-driven execution model.

**Overall Verdict:** High implementation quality. The system is architecturally sound and implements critical safety and quality gates (e.g., Board Ratification, E2B Sandboxing) that are often missing in multi-agent frameworks.

---

## 2. Architectural Analysis

### 2.1 Governance Flow (The "Guardrails")
The system implements a strict linear progression for project startup:
`Discovery` $\rightarrow$ `Strategy` $\rightarrow$ `Audit` $\rightarrow$ `Constitution` $\rightarrow$ `Board Ratification` $\rightarrow$ `Execution`.

- **Discovery Layer**: Implemented via `DiscoveryAgent`, which interacts with the Board to narrow scope.
- **Strategy & Audit**: A a sophisticated loop where `StrategyAgent` and `AuditorAgent` negotiate architecture. The use of a 3-round convergence loop in `main.py` prevents infinite planning.
- **Constitution**: Acts as the "Project Law." The transition to `approved` status effectively serves as the "Execution Token."
- **Ratification**: The board must explicitly approve the project and milestones, ensuring the human remains the final authority.

### 2.2 Execution Engine
The execution plane is decoupled from the API via NATS, allowing for asynchronous, scalable task processing.

- **Orchestration**: The `orchestrator_agent.py` uses a LangGraph state machine to monitor milestone health. It correctly handles "Blocked" states and escalates failures to the board.
- **Worker Loop**: The `WorkerAgent` employs a "Generate $\rightarrow$ Validate $\rightarrow$ Fix" loop.
- **Validation**: The integration of `python_validator.py`/`node_validator.py` and **E2B Sandboxing** provides a high-standard guarantee that generated code is not only syntactically correct but functionally executable.
- **Stop Conditions**: The system avoids infinite work through `max_attempts` (4) per task and a fixed number of milestones defined in the constitution.

### 2.3 Accountability & Memory
The system treats accountability as a first-class citizen.

- **Traceability**: Every task and artifact is linked to an owner and a milestone.
- **Agent Reputation**: A novel implementation where agent reputation is dynamically adjusted based on the number of attempts required to pass validation.
- **Project Memory**: Episodic memory is stored via `MemoryManager`, and relevant context is injected into agents via a RAG pipeline (`retrieve_relevant_code`).

---

## 3. Detailed Findings & Gaps

### 3.1 Critical Gaps (Missing Implementation)
| Feature | Status | Analysis |
| :--- | :--- | :--- |
| **Decision Log** | ❌ **Missing** | The `Decision` model is defined in `models.py` but is **completely unused** in the codebase. Strategic decisions are saved as `Artifact`s (JSON), losing the structured metadata (rationale, alternatives considered) defined in the spec. |
| **Execution Token** | ⚠️ **Partial** | There is no explicit `ExecutionToken` entity. The system relies on `Project.status == "approved"`. While functionally equivalent, it lacks the versioning/hash check mentioned in the spec. |
| **Project-Scoped Reset** | ✅ **Implemented** | Project-specific memory and workspaces are isolated by `project_id`. |

### 3.2 Technical Debt & Risks
- **Hardcoded Limits**: The `MAX_AUDIT_ROUNDS = 3` and `max_attempts = 4` are hardcoded in `main.py` and `worker.py`. These should be moved to `SystemConfig`.
- **Path Traversal**: While `WorkerAgent` has a basic boundary check (`absolute_path.startswith(workspace_boundary)`), the sanitization of LLM-provided paths is fragile and relies on regex.
- **NATS Dependency**: The system is heavily dependent on NATS. While a great choice for distribution, the lack of a fallback or "local-mode" for users without NATS installed might hinder the "Local-First" goal.
- **Frontend-Backend Coupling**: The API uses a high number of specialized endpoints (e.g., `/projects/{project_id}/strategy_audit`). This makes the API rigid; a more generic "action" or "pipeline" endpoint would be more flexible.

---

## 4. Code Quality Audit

### 4.1 Backend (Python/FastAPI)
- **Idioms**: Good use of FastAPI dependencies (`Depends(get_db)`) and Pydantic models.
- **Concurrency**: Effective use of `asyncio` and `BackgroundTasks`. The use of a separate thread for NATS publishing in `worker.py` is a pragmatic solution to bridge sync/async boundaries.
- **Error Handling**: Most endpoints are wrapped in try-except blocks, though some `print` statements are used instead of the `logger` in `main.py`.

### 4.2 Data Layer (SQLAlchemy)
- **Schema**: The schema is normalized and closely maps to the specification.
- **Performance**: Use of `synchronize_session=False` in bulk deletes is a good optimization.

---

## 5. Recommendations for Improvement

1. **Implement the Decision Log**: Connect the `StrategyAgent` and `Orchestrator` to the `Decision` table. This is a key requirement for "Accountability by Default."
2. **Externalize Hyperparameters**: Move retry limits and round counts to the `SystemConfig` table so the Board can tune the system's "persistence" without code changes.
3. **Strengthen Path Sanitization**: Replace the regex-based path stripping with a dedicated library or a more robust whitelist approach to prevent potential directory traversal.
4. **Introduce a "Dry Run" Mode**: Allow the Board to simulate the execution of a milestone (generating tasks and predicted artifacts) before authorizing the actual run.
