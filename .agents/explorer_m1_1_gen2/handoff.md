# Handoff Report: Milestone 1 Review Fixes Analysis & Design

## 1. Observation

Direct inspection of the codebase verified the following:

### A. Teardown Failure in `delete_project`
- **File**: `backend/main.py` (lines 205-235)
- **Code**:
  ```python
  # Manually bulk delete all child tables to prevent Postgres ForeignKey violations
  # Order matters: delete children before parents
  
  # 1. Tasks (depend on Milestones)
  db.query(models.Task).filter(
      models.Task.milestone_id.in_(
          db.query(models.Milestone.id).filter(models.Milestone.project_id == project_id)
      )
  ).delete(synchronize_session=False)
  
  # 2. Project-scoped entities
  db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
  ...
  # 3. Milestones (depend on Constitutions)
  db.query(models.Milestone).filter(models.Milestone.project_id == project_id).delete(synchronize_session=False)
  ```
- **File**: `backend/models.py`
- **Missing Models with Foreign Key pointing to `projects.id`**:
  - `Decision` (lines 79-91): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `CodeChunk` (lines 109-117): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `AgentProfile` (lines 142-152): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `ProjectEvent` (lines 160-168): `project_id = Column(Integer, ForeignKey("projects.id"))`

### B. Missing Auth Protection
- **File**: `backend/main.py` (lines 182-183, 550-551, 742-743)
- **Code**:
  - Delete project:
    ```python
    @app.delete("/projects/{project_id}")
    def delete_project(project_id: int, db: Session = Depends(get_db)):
    ```
  - Strategy Audit:
    ```python
    @app.post("/projects/{project_id}/strategy_audit")
    def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):
    ```
  - Refine:
    ```python
    @app.post("/projects/{project_id}/refine")
    def refine_project(project_id: int, db: Session = Depends(get_db)):
    ```

### C. Fragile String Concatenation in `APIClient`
- **File**: `e2e_tests/conftest.py` (lines 37-47)
- **Code**:
  ```python
  def get(self, endpoint: str, **kwargs) -> requests.Response:
      return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
  ```

### D. Vite Port Mismatch in `start_local.bat`
- **File**: `start_local.bat` (line 17)
- **Code**:
  ```batch
  echo All services started! Check http://localhost:3000
  ```

---

## 2. Logic Chain

1. **Issue 1 (Project Teardown)**: 
   - `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` all reference `projects.id` via foreign key constraints in `models.py`.
   - When a project runs, it creates entries in these tables.
   - Calling the DELETE endpoint currently leaves these child rows orphaned, causing an `IntegrityError` (foreign key constraint violation) in the database.
   - Deleting these child rows under `# 2. Project-scoped entities` before deleting the parent project resolves the constraint violation.

2. **Issue 2 (Missing Auth)**:
   - The endpoints `delete_project`, `run_strategy_and_audit`, and `refine_project` are modifying operations.
   - Other modifying endpoints in `main.py` require `_auth=Depends(verify_api_key)`.
   - Adding `_auth=Depends(verify_api_key)` protects these three endpoints from unauthorized requests.

3. **Issue 3 (APIClient Concatenation)**:
   - `self.base_url` has trailing slashes removed.
   - If `endpoint` lacks a leading slash (e.g. `projects`), `f"{self.base_url}{endpoint}"` constructs `http://localhost:8000projects`.
   - Stripping any leading slashes from `endpoint` and inserting a fixed `/` separator (i.e. `f"{self.base_url}/{endpoint.lstrip('/')}"`) guarantees exactly one slash separator.

4. **Issue 4 (Vite Port Mismatch)**:
   - Vite is configured to host the frontend on port `5173`.
   - `start_local.bat` outputs port `3000` to the user interface.
   - Correcting the port output in the batch script to `5173` ensures accurate user guidance.

---

## 3. Caveats

- No caveats. The SQL dependencies, auth configuration, test utility classes, and run scripts have been verified.

---

## 4. Conclusion & Proposed Code Changes

The fixes are straightforward, localized, and ready for implementation.

### Proposed Changes

#### A. `backend/main.py`
Add manual cleanup of `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` in `delete_project`. Add `_auth=Depends(verify_api_key)` to `delete_project`, `run_strategy_and_audit`, and `refine_project`.

```python
# Before (delete_project)
@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):

# After (delete_project)
@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
```

```python
# Before (run_strategy_and_audit)
@app.post("/projects/{project_id}/strategy_audit")
def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):

# After (run_strategy_and_audit)
@app.post("/projects/{project_id}/strategy_audit")
def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
```

```python
# Before (refine_project)
@app.post("/projects/{project_id}/refine")
def refine_project(project_id: int, db: Session = Depends(get_db)):

# After (refine_project)
@app.post("/projects/{project_id}/refine")
def refine_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
```

```python
# Before (teardown in delete_project)
    # 2. Project-scoped entities
    db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
    
    # Optional governance tables (might not exist if not populated, but safe to delete)

# After (teardown in delete_project)
    # 2. Project-scoped entities
    db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
    db.query(models.Decision).filter(models.Decision.project_id == project_id).delete(synchronize_session=False)
    db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).delete(synchronize_session=False)
    db.query(models.AgentProfile).filter(models.AgentProfile.project_id == project_id).delete(synchronize_session=False)
    db.query(models.ProjectEvent).filter(models.ProjectEvent.project_id == project_id).delete(synchronize_session=False)
    
    # Optional governance tables (might not exist if not populated, but safe to delete)
```

#### B. `e2e_tests/conftest.py`
Rewrite `APIClient` methods to build URLs with explicit slashes.

```python
# Before (APIClient methods)
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.delete(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)

# After (APIClient methods)
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return requests.get(url, headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return requests.post(url, headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return requests.put(url, headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        return requests.delete(url, headers=self.headers, **kwargs)
```

#### C. `start_local.bat`
Modify print statement to target port 5173.

```batch
# Before (line 17)
echo All services started! Check http://localhost:3000

# After (line 17)
echo All services started! Check http://localhost:5173
```

---

## 5. Verification Method

To verify these changes:
1. **Apply the Proposed Edits** to `backend/main.py`, `e2e_tests/conftest.py`, and `start_local.bat`.
2. **Verify Port Mismatch**: Execute `start_local.bat` and ensure it prints:
   `All services started! Check http://localhost:5173`
3. **Verify Auth Requirement**:
   - Run the backend service.
   - Execute a DELETE request to `/projects/{project_id}`, POST to `/projects/{project_id}/strategy_audit`, or POST to `/projects/{project_id}/refine` without an authorization header:
     `curl -X DELETE http://localhost:8000/projects/1`
   - Verify it returns `401 Unauthorized`.
4. **Verify Teardown Cleanup**:
   - Create a test project and populate child tables (`Decision`, `CodeChunk`, `AgentProfile`, `ProjectEvent`).
   - Run the deletion request with authorized headers:
     `curl -H "Authorization: Bearer oneboard_admin_secret" -X DELETE http://localhost:8000/projects/{project_id}`
   - Verify it returns `200 OK` (with status `deleted`) and the parent project is completely removed from the database without foreign key constraint violations.
5. **Verify APIClient URL Construction**:
   - Use pytest to execute E2E tests:
     `pytest e2e_tests`
   - Verify that all endpoints resolve and tests execute without URL connection errors.

---

## 6. Synthesis

- **Consensus**: All peer investigation reports and code reviews confirm that `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` lack deletion logic in the `delete_project` endpoint. There is also consensus that the three mutating endpoints (`delete_project`, `run_strategy_and_audit`, `refine_project`) are exposed without authentication verification, that Vite uses port `5173` rather than `3000`, and that the `APIClient` requires safe URL path concatenation.
- **Resolved Conflicts**: None. All analyses agree on root causes, scopes, and target fixes.
- **Dissenting Views**: None.
- **Gaps**: None.
