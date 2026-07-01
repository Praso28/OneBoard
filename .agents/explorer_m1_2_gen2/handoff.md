# Handoff Report - Milestone 1 Review Fix Strategy

## 1. Observation

### Issue 1: Critical project deletion teardown failure
In `backend/main.py`, the `delete_project` function (lines 182-238) handles database cleanup when a project is deleted. While it performs manual cleanup on several child models to prevent Postgres foreign key IntegrityErrors, it lacks cleanup for several other models.

* **Main Route Definition (`backend/main.py` lines 182-184):**
  ```python
  @app.delete("/projects/{project_id}")
  def delete_project(project_id: int, db: Session = Depends(get_db)):
  ```

* **Current Cleanup Logic (`backend/main.py` lines 205-238):**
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
      
      # Optional governance tables (might not exist if not populated, but safe to delete)
      if hasattr(models, 'AgentAccountabilityLog'):
          db.query(models.AgentAccountabilityLog).filter(models.AgentAccountabilityLog.project_id == project_id).delete(synchronize_session=False)
      if hasattr(models, 'ProjectStateSnapshot'):
          db.query(models.ProjectStateSnapshot).filter(models.ProjectStateSnapshot.project_id == project_id).delete(synchronize_session=False)
      if hasattr(models, 'NatsEventLog'):
          db.query(models.NatsEventLog).filter(models.NatsEventLog.project_id == project_id).delete(synchronize_session=False)
      if hasattr(models, 'Report'):
          db.query(models.Report).filter(models.Report.project_id == project_id).delete(synchronize_session=False)

      # 3. Milestones (depend on Constitutions)
      db.query(models.Milestone).filter(models.Milestone.project_id == project_id).delete(synchronize_session=False)
      
      # 4. Constitutions (depend on Project)
      db.query(models.Constitution).filter(models.Constitution.project_id == project_id).delete(synchronize_session=False)

      # 5. Finally, delete the Project
      db.query(models.Project).filter(models.Project.id == project_id).delete(synchronize_session=False)
  ```

* **Missing Child Models (`backend/models.py`):**
  The following models also define a `ForeignKey("projects.id")` but are omitted from manual deletion, leading to SQL integrity violations upon deletion of a project that possesses these records:
  - `Decision` (lines 79-91): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `CodeChunk` (lines 109-117): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `AgentProfile` (lines 142-152): `project_id = Column(Integer, ForeignKey("projects.id"))`
  - `ProjectEvent` (lines 160-168): `project_id = Column(Integer, ForeignKey("projects.id"))`

---

### Issue 2: Missing Auth context on key endpoints
In `backend/main.py`, three endpoints lack auth security configuration, unlike other modifying/sensitive routes:

* **Endpoint 1: Delete Project (`backend/main.py` lines 182-183):**
  ```python
  @app.delete("/projects/{project_id}")
  def delete_project(project_id: int, db: Session = Depends(get_db)):
  ```

* **Endpoint 2: Strategy Audit (`backend/main.py` lines 550-551):**
  ```python
  @app.post("/projects/{project_id}/strategy_audit")
  def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):
  ```

* **Endpoint 3: Refine Project (`backend/main.py` lines 742-743):**
  ```python
  @app.post("/projects/{project_id}/refine")
  def refine_project(project_id: int, db: Session = Depends(get_db)):
  ```

---

### Issue 3: String concatenation safety in `APIClient`
In `e2e_tests/conftest.py` lines 37-47, the helper `APIClient` class directly concatenates `self.base_url` and the `endpoint` argument:

```python
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.delete(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
```

Although `self.base_url = base_url.rstrip('/')` is run in `__init__`, if a caller specifies an endpoint string without a leading slash, e.g. `projects`, this yields a broken URL path like `http://localhost:8000projects`.

---

### Issue 4: Vite port mismatch in `start_local.bat`
In `start_local.bat` line 17, the script prints an incorrect port for the Vite frontend:
```batch
echo All services started! Check http://localhost:3000
```
However, the frontend starts via Vite on port `5173` (matching the default URL in `e2e_tests/conftest.py` line 16).

---

## 2. Logic Chain

1. **Issue 1 (Teardown Failure)**: 
   - *Observation*: `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` reference `projects.id` via foreign key constraints.
   - *Observation*: `delete_project` executes a deletion query against `projects` while retaining active references in the above models.
   - *Conclusion*: This leads directly to database integrity failures. The endpoint must delete child rows from `Decision`, `CodeChunk`, `AgentProfile`, and `ProjectEvent` before the parent `Project` row is deleted.

2. **Issue 2 (Missing Auth)**:
   - *Observation*: Sensitive endpoints `delete_project`, `run_strategy_and_audit`, and `refine_project` accept requests without validating authentication tokens.
   - *Observation*: Other endpoints utilize `_auth=Depends(verify_api_key)`.
   - *Conclusion*: Incorporating the same `Depends(verify_api_key)` pattern ensures security context validation.

3. **Issue 3 (URL Concatenation Safety)**:
   - *Observation*: URL generation is implemented as `f"{self.base_url}{endpoint}"`.
   - *Observation*: Trailing slashes are stripped from `self.base_url`.
   - *Conclusion*: Stripping leading slashes from `endpoint` and inserting a fixed `/` separator (e.g. `f"{self.base_url}/{endpoint.lstrip('/')}"`) guarantees single-slash spacing regardless of the string format of `endpoint`.

4. **Issue 4 (Vite Port Mismatch)**:
   - *Observation*: Frontend default port is 5173.
   - *Observation*: `start_local.bat` outputs port 3000.
   - *Conclusion*: Changing the port number to 5173 corrects the instruction output.

---

## 3. Caveats

- **No Caveats**: The local sqlite structure and model schemas in `backend/models.py` have been fully investigated and verified.

---

## 4. Conclusion & Proposed Code Changes

The following precise code changes are proposed to resolve all four identified issues.

### Proposed Changes for `backend/main.py`
Add manual cleanup for the missing models inside `delete_project`, and add the auth check context parameter `_auth=Depends(verify_api_key)` to the three affected routes.

```diff
diff --git a/backend/main.py b/backend/main.py
--- a/backend/main.py
+++ b/backend/main.py
@@ -182,3 +182,3 @@
 @app.delete("/projects/{project_id}")
-def delete_project(project_id: int, db: Session = Depends(get_db)):
+def delete_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
     db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
@@ -215,3 +215,7 @@
     # 2. Project-scoped entities
     db.query(models.Artifact).filter(models.Artifact.project_id == project_id).delete(synchronize_session=False)
+    db.query(models.Decision).filter(models.Decision.project_id == project_id).delete(synchronize_session=False)
+    db.query(models.CodeChunk).filter(models.CodeChunk.project_id == project_id).delete(synchronize_session=False)
+    db.query(models.AgentProfile).filter(models.AgentProfile.project_id == project_id).delete(synchronize_session=False)
+    db.query(models.ProjectEvent).filter(models.ProjectEvent.project_id == project_id).delete(synchronize_session=False)
     
@@ -550,3 +554,3 @@
 @app.post("/projects/{project_id}/strategy_audit")
-def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db)):
+def run_strategy_and_audit(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
     db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
@@ -742,3 +746,3 @@
 @app.post("/projects/{project_id}/refine")
-def refine_project(project_id: int, db: Session = Depends(get_db)):
+def refine_project(project_id: int, db: Session = Depends(get_db), _auth=Depends(verify_api_key)):
     db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
```

### Proposed Changes for `e2e_tests/conftest.py`
Modify `APIClient` methods to build URLs with explicit slashes.

```diff
diff --git a/e2e_tests/conftest.py b/e2e_tests/conftest.py
--- a/e2e_tests/conftest.py
+++ b/e2e_tests/conftest.py
@@ -37,11 +37,15 @@
     def get(self, endpoint: str, **kwargs) -> requests.Response:
-        return requests.get(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
+        url = f"{self.base_url}/{endpoint.lstrip('/')}"
+        return requests.get(url, headers=self.headers, **kwargs)
 
     def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
-        return requests.post(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)
+        url = f"{self.base_url}/{endpoint.lstrip('/')}"
+        return requests.post(url, headers=self.headers, json=json, **kwargs)
 
     def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
-        return requests.put(f"{self.base_url}{endpoint}", headers=self.headers, json=json, **kwargs)
+        url = f"{self.base_url}/{endpoint.lstrip('/')}"
+        return requests.put(url, headers=self.headers, json=json, **kwargs)
 
     def delete(self, endpoint: str, **kwargs) -> requests.Response:
-        return requests.delete(f"{self.base_url}{endpoint}", headers=self.headers, **kwargs)
+        url = f"{self.base_url}/{endpoint.lstrip('/')}"
+        return requests.delete(url, headers=self.headers, **kwargs)
```

### Proposed Changes for `start_local.bat`
Modify line 17 to display correct local URL port.

```diff
diff --git a/start_local.bat b/start_local.bat
--- a/start_local.bat
+++ b/start_local.bat
@@ -17,2 +17,2 @@
-echo All services started! Check http://localhost:3000
+echo All services started! Check http://localhost:5173
```

---

## 5. Verification Method

To verify these proposed changes:
1. **Apply the patch/proposed changes** to the respective files.
2. **Execute backend test coverage**:
   From the repository root, verify that the endpoints execute, require auth, and delete projects cleanly (checking SQLite or Postgres logs to verify teardown success) by running:
   ```bash
   pytest test_e2e.py test_e2e_2.py
   ```
3. **Inspect the batch file output**: Run `start_local.bat` and verify it displays:
   `All services started! Check http://localhost:5173`
