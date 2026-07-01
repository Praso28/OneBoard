# Milestone 1 Review: Fix Strategy and Design Analysis

This report outlines the observations, logical reasoning, proposed changes, and verification methods for resolving the four issues identified during the Milestone 1 Review.

---

## 1. Observation

### 1.1 Teardown Failure: Missing Manual Cleanup
In `backend/models.py`, the following database models define a foreign key referencing `projects.id`:
- `Decision` (lines 79–91):
  ```python
  class Decision(Base):
      __tablename__ = "decisions"
      id = Column(Integer, primary_key=True, index=True)
      project_id = Column(Integer, ForeignKey("projects.id"))
  ```
- `CodeChunk` (lines 109–117):
  ```python
  class CodeChunk(Base):
      __tablename__ = "code_chunks"
      id = Column(Integer, primary_key=True, index=True)
      project_id = Column(Integer, ForeignKey("projects.id"))
  ```
- `AgentProfile` (lines 142–152):
  ```python
  class AgentProfile(Base):
      __tablename__ = "agent_profiles"
      id = Column(Integer, primary_key=True, index=True)
      project_id = Column(Integer, ForeignKey("projects.id"))
  ```
- `ProjectEvent` (lines 160–169):
  ```python
  class ProjectEvent(Base):
      __tablename__ = "project_events"
      id = Column(Integer, primary_key=True)
      project_id = Column(Integer, ForeignKey("projects.id"))
  ```

In `backend/main.py`, the `delete_project` endpoint (lines 182–238) fails to clean up these four tables prior to deleting the project. 

### 1.2 Missing Auth Protection
In `backend/main.py`, the following endpoints lack `_auth=Depends(verify_api_key)` in their arguments:
- `/projects/{project_id}` [DELETE] (lines 182-183):
  ```python
  @app.delete("/projects/{project_id}")
  def delete_project(project_id: int, db: Session = Depends(get_db)):
  ```
- `/projects/{project_id}/strategy_audit` [POST] (lines 550–551):
  ```python
  @app.post("/projects/{project_id}/strategy_audit")
  def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):
  ```
- `/projects/{project_id}/refine` [POST] (lines 742–743):
  ```python
  @app.post("/projects/{project_id}/refine")
  def refine_project(project_id: int, db: Session = Depends(get_db)):
  ```

### 1.3 Unsafe String Concat in `APIClient`
In `e2e_tests/conftest.py`, the helper `APIClient` (lines 28–48) constructs target URLs by simple string interpolation `f"{self.base_url}{endpoint}"`:
```python
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
```
If `endpoint` is passed without a leading slash, it results in malformed URLs.

### 1.4 Vite Port Mismatch in `start_local.bat`
In `start_local.bat` (line 17), the print message references port `3000` instead of `5173`:
```batch
17: echo All services started! Check http://localhost:3000
```

---

## 2. Logic Chain

1. **Foreign Key Constraints**: Deleting a record in the `projects` table without first removing child records in tables that reference its primary key (`projects.id`) triggers a foreign key `IntegrityError` in relational databases such as PostgreSQL. Manual cleanup is required during bulk deletes (where DB-level cascading is not fully configured or enabled on the session).
2. **Endpoint Authentication**: Administrative actions, specifically project deletion, refinement, and execution-triggering audits, modify runtime state and must be authenticated to prevent unauthorized access. Adding the fastapi dependency `_auth=Depends(verify_api_key)` leverages the existing API key verification system to secure these routes.
3. **URL Resiliency**: Using a consolidated URL constructor that removes duplicate/missing slashes makes the E2E test client more robust. Stripping the leading slash of the endpoint and joining it with `/` ensures that the URL is always correctly formatted regardless of endpoint string layout.
4. **Dev Port Accuracy**: Vite dev server defaults to port `5173`. The printed message in `start_local.bat` must match the port that Vite is configured to use to prevent user confusion.

---

## 3. Caveats

- We assume `models.Decision`, `models.CodeChunk`, `models.AgentProfile`, and `models.ProjectEvent` are the only core models referencing `projects.id` that were omitted from `delete_project`.
- We assume `verify_api_key` is already imported and functional in `backend/main.py`.

---

## 4. Conclusion and Proposed Code Changes

The following changes are proposed to resolve all identified issues:

### 4.1 Changes to `backend/main.py`
Add authentication context to the three routes and update `delete_project` with manual database cleanup queries for the missing models.

#### Proposed Diff for `delete_project` (Lines 182-238):
```python
<<<<
@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
====
@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
>>>>
```

And inside `delete_project` (Lines 215-227):
```python
<<<<
    # 2. Project-scoped entities
    db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
    
    # Optional governance tables (might not exist if not populated, but safe to delete)
    if hasattr(models, 'AgentAccountabilityLog'):
        db.query(models.AgentAccountabilityLog).filter(models.AgentAccountabilityLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'ProjectStateSnapshot'):
        db.query(models.ProjectStateSnapshot).filter(models.ProjectStateSnapshot.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'NatsEventLog'):
        db.query(models.NatsEventLog).filter(models.NatsEventLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'Report'):
        db.query(models.Report).filter(models.Report.project_id == project_id).delete(synchronize_session=False)
====
    # 2. Project-scoped entities
    db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
    db.query(models.Decision).filter(models.Decision.project_id == project_id).delete(synchronize_session=False)
    db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).delete(synchronize_session=False)
    db.query(models.AgentProfile).filter(models.AgentProfile.project_id == project_id).delete(synchronize_session=False)
    db.query(models.ProjectEvent).filter(models.ProjectEvent.project_id == project_id).delete(synchronize_session=False)
    
    # Optional governance tables (might not exist if not populated, but safe to delete)
    if hasattr(models, 'AgentAccountabilityLog'):
        db.query(models.AgentAccountabilityLog).filter(models.AgentAccountabilityLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'ProjectStateSnapshot'):
        db.query(models.ProjectStateSnapshot).filter(models.ProjectStateSnapshot.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'NatsEventLog'):
        db.query(models.NatsEventLog).filter(models.NatsEventLog.project_id == project_id).delete(synchronize_session=False)
    if hasattr(models, 'Report'):
        db.query(models.Report).filter(models.Report.project_id == project_id).delete(synchronize_session=False)
>>>>
```

#### Proposed Diff for `run_strategy_and_audit` (Lines 550-551):
```python
<<<<
@app.post("/projects/{project_id}/strategy_audit")
def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):
====
@app.post("/projects/{project_id}/strategy_audit")
def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
>>>>
```

#### Proposed Diff for `refine_project` (Lines 742-743):
```python
<<<<
@app.post("/projects/{project_id}/refine")
def refine_project(project_id: int, db: Session = Depends(get_db)):
====
@app.post("/projects/{project_id}/refine")
def refine_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
>>>>
```

---

### 4.2 Changes to `e2e_tests/conftest.py`
Add `_make_url` helper in `APIClient` class to safely join the base URL and target endpoint.

#### Proposed Diff:
```python
<<<<
class APIClient:
    """Helper client using requests to interact with backend endpoints during E2E tests."""
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.delete(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
====
class APIClient:
    """Helper client using requests to interact with backend endpoints during E2E tests."""
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def _make_url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(self._make_url(endpoint), headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(self._make_url(endpoint), headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(self._make_url(endpoint), headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.delete(self._make_url(endpoint), headers=self.headers, **kwargs)
>>>>
```

---

### 4.3 Changes to `start_local.bat`
Update the printed local port number.

#### Proposed Diff (Line 17):
```batch
<<<<
echo All services started! Check http://localhost:3000
====
echo All services started! Check http://localhost:5173
>>>>
```

---

## 5. Verification Method

### 5.1 Verification Commands
To ensure that all changes are sound, the following tests should be executed:
- Run backend tests:
  ```bash
  cd backend
  pytest
  ```
- Run E2E tests:
  ```bash
  pytest e2e_tests/
  ```

### 5.2 Manual Inspection
- Verify that `verify_api_key` imports and resolves correctly when hitting the three secured endpoints without a token.
- Verify that project teardown cleans up all `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` rows for the targeted project ID without causing `IntegrityError` exceptions.
