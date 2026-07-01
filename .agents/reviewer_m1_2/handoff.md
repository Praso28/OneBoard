# Handoff Report: E2E Test Infrastructure Review

This report provides a detailed code review, verification, and adversarial analysis of the E2E test infrastructure and pre-flight tests.

---

## 1. Observation

The following files and sections were directly inspected:

### A. `e2e_tests/requirements.txt`
Contains E2E dependencies:
```
1: pytest>=8.0.0
2: playwright>=1.40.0
3: pytest-playwright>=0.4.0
4: requests>=2.31.0
5: python-dotenv>=1.0.0
```

### B. `e2e_tests/conftest.py`
1. Environment variables and token settings:
   - Line 16: `return os.getenv("E2E_FRONTEND_URL", "http://localhost:5173")`
   - Line 21: `return os.getenv("E2E_BACKEND_URL", "http://localhost:8000")`
   - Line 26: `return os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")`
2. `APIClient` methods:
   - Lines 31-47:
     ```python
     self.base_url = base_url.rstrip('/')
     ...
     def get(self, endpoint: str, **kwargs) -> requests.Response:
         return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
     ```
3. `temp_project` teardown block:
   - Lines 100-104:
     ```python
     project_id = project_data.get("id")
     if project_id:
         del_resp = api_client.delete(f"/projects/{project_id}")
     ```

### C. `backend/models.py`
1. Database relationships for `Project` model (lines 18-20):
   ```python
   constitutions = relationship("Constitution", back_populates="project", cascade="all, delete-orphan")
   milestones = relationship("Milestone", back_populates="project", cascade="all, delete-orphan")
   artifacts = relationship("Artifact", back_populates="project", cascade="all, delete-orphan")
   ```
2. Other tables referencing `projects.id` without explicit relationships or cascades in `Project` (lines 79-168):
   - `Decision`: `project_id = Column(Integer, ForeignKey("projects.id"))`
   - `CodeChunk`: `project_id = Column(Integer, ForeignKey("projects.id"))`
   - `AgentProfile`: `project_id = Column(Integer, ForeignKey("projects.id"))`
   - `ProjectEvent`: `project_id = Column(Integer, ForeignKey("projects.id"))`

### D. `backend/main.py`
1. Endpoint delete project logic (lines 205-235):
   ```python
   # Manually bulk delete all child tables to prevent Postgres ForeignKey violations
   db.query(models.Task).filter(...).delete(synchronize_session=False)
   db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
   if hasattr(models, 'AgentAccountabilityLog'):
       db.query(models.AgentAccountabilityLog)...
   # [CodeChunk, AgentProfile, ProjectEvent, and Decision are not deleted here]
   ```
2. Endpoint decorators and security context (lines 182, 550, 742):
   - `@app.delete("/projects/{project_id}")` (No verification check)
   - `@app.post("/projects/{project_id}/strategy_audit")` (No verification check)
   - `@app.post("/projects/{project_id}/refine")` (No verification check)

---

## 2. Logic Chain

1. **Teardown Failures**: 
   - `models.py` defines `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` models with a foreign key constraint pointing to `projects.id`.
   - The database schema is generated with default foreign keys which prevent deletion of referenced parent rows (no `ondelete="CASCADE"`).
   - In `backend/main.py`, the `delete_project` endpoint manually cleans up several child tables but misses `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent`.
   - Therefore, if a project accumulates records in any of these four tables during test execution, invoking `DELETE /projects/{project_id}` will fail with an `IntegrityError` (database foreign key violation).
   - Consequently, the `temp_project` teardown block in `conftest.py` will fail with a `500 Internal Server Error`, leaving dirty test projects in the database.

2. **Security & Authentication Leaks**:
   - The backend enforces `Depends(verify_api_key)` on certain endpoints (e.g. `POST /projects/`, `POST /constitutions/`, etc.).
   - However, `DELETE /projects/{project_id}`, `POST /projects/{project_id}/strategy_audit`, and `POST /projects/{project_id}/refine` completely lack authorization decorators.
   - Therefore, any external client can delete active projects or trigger highly resource-intensive agent planning/execution tasks.

3. **URL Concatenation Issue**:
   - The `APIClient` utility in `conftest.py` strip-slashes the base URL: `self.base_url = base_url.rstrip('/')`.
   - It constructs endpoints via: `f"{self.base_url}{endpoint}"`.
   - If an endpoint string does not start with a slash (e.g., `projects/`), it will result in `http://localhost:8000projects/`.

---

## 3. Caveats

- Tests were analyzed statically due to local environment execution boundaries (terminal prompts for user approval timed out).
- Database foreign key constraints were evaluated based on the SQLAlchemy models (`models.py`) and standard relational database behaviors. If the database runtime is SQLite, it might not enforce foreign keys unless `PRAGMA foreign_keys = ON;` is explicitly enabled, but production runs Postgres which strictly enforces them.

---

## 4. Conclusion

### Review Summary

**Verdict**: REQUEST_CHANGES

The E2E test setup is generally well-structured and implements realistic page navigation and console tracking. However, critical gaps in the backend's deletion endpoint and lacking authentication checks pose serious risks to both E2E teardown robustness and production security.

---

### Findings

#### [Critical] Finding 1: Database Integrity Violations during Project Teardown
- **What**: Project deletion fails due to orphaned records.
- **Where**: `backend/main.py` (lines 205-235) & `backend/models.py`
- **Why**: Models `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` refer to the project without `ondelete="CASCADE"` in SQLAlchemy, and the backend `/projects/{project_id}` DELETE route does not clean up these tables. When tests trigger agent actions, these records are populated, causing the DELETE route to crash on foreign key constraint checks.
- **Suggestion**: Update the `delete_project` endpoint in `backend/main.py` to delete related `CodeChunk`, `AgentProfile`, `ProjectEvent`, and `Decision` records before deleting the project. Alternatively, add `ondelete="CASCADE"` to the foreign key definitions.

#### [Major] Finding 2: Missing Authentication on Heavy/Mutating API Routes
- **What**: Several sensitive endpoints lack authentication.
- **Where**: `backend/main.py` (e.g., `/projects/{project_id}` DELETE, `/projects/{project_id}/strategy_audit` POST, `/projects/{project_id}/refine` POST)
- **Why**: Allows unauthenticated clients to delete data or invoke expensive agent processing pipelines.
- **Suggestion**: Apply `_auth=Depends(verify_api_key)` to all mutating/orchestration endpoints in `backend/main.py`.

#### [Minor] Finding 3: Dead Code / Unused Fixture
- **What**: The `temp_project` fixture is defined but never used.
- **Where**: `e2e_tests/conftest.py` (lines 82-104)
- **Why**: No pre-flight tests in `test_preflight.py` utilize this fixture.
- **Suggestion**: Retain for future test suites, but document its purpose clearly or remove if obsolete.

#### [Minor] Finding 4: Fragile Endpoint Concatenation in `APIClient`
- **What**: String concatenation fails if the endpoint parameter lacks a leading slash.
- **Where**: `e2e_tests/conftest.py` (lines 37-47)
- **Why**: It executes `f"{self.base_url}{endpoint}"`.
- **Suggestion**: Change to `f"{self.base_url}/{endpoint.lstrip('/')}"`.

#### [Minor] Finding 5: Vite Port Configuration Mismatch
- **What**: Batch script output mismatch.
- **Where**: `start_local.bat` (line 17)
- **Why**: The batch file outputs `Check http://localhost:3000`, but Vite serves the frontend on `http://localhost:5173`.
- **Suggestion**: Update the batch print statement to output `http://localhost:5173`.

---

### Challenge Summary

**Overall risk assessment**: MEDIUM

---

### Challenges

#### [High] Challenge 1: DB Cascade Teardown Failure Under Real Runs
- **Assumption challenged**: That the `temp_project` fixture will reliably clean up test databases.
- **Attack scenario**: A multi-step E2E test runs full project lifecycle. It creates code chunks in RAG (`CodeChunk` table) and populates agent workspace logs (`ProjectEvent` table). At the end of the test, teardown invokes the project deletion API.
- **Blast radius**: The project deletion fails. Database builds up persistent garbage. Pytest execution returns teardown errors.
- **Mitigation**: Ensure cascade delete behavior for all project child tables.

#### [Medium] Challenge 2: Browser Dependency Crash
- **Assumption challenged**: That standard `pip install -r requirements.txt` is sufficient to run E2E tests.
- **Attack scenario**: Developer runs `pytest e2e_tests` on a fresh system.
- **Blast radius**: Test framework crashes immediately because Playwright browser binaries are not present.
- **Mitigation**: Document the requirement of `playwright install` in `README.md` or check for browser installation dynamically.

---

## 5. Verification Method

To verify these issues independently:
1. **Teardown Verification**:
   - Manually insert a `ProjectEvent` or `CodeChunk` associated with a project ID in the database:
     `INSERT INTO project_events (project_id, agent_id, role, content) VALUES (<project_id>, 'test_agent', 'developer', 'verification');`
   - Trigger a DELETE call to `/projects/<project_id>`:
     `curl -X DELETE http://localhost:8000/projects/<project_id>`
   - Confirm it returns `500 Internal Server Error` due to constraint violation.
2. **Auth Bypass Verification**:
   - Issue a DELETE command to a project without providing any token:
     `curl -X DELETE http://localhost:8000/projects/<project_id>`
   - Verify it deletes the project (returns status 200) instead of throwing `401 Unauthorized`.
