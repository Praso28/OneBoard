# Handoff Report — E2E Test Suite Infrastructure Setup

## 1. Observation
We observed the following regarding the codebase structure, authentication, and API endpoints:
1. **No `e2e_tests` directory**: The path `f:\D_backup\Work\OneBoard\e2e_tests` does not exist. However, several test scripts using the `requests` library exist at the root level:
   - `f:\D_backup\Work\OneBoard\test_e2e.py`
   - `f:\D_backup\Work\OneBoard\test_e2e_2.py`
   - `f:\D_backup\Work\OneBoard\test_quick.py`
   - `f:\D_backup\Work\OneBoard\test_approve.py`
   - `f:\D_backup\Work\OneBoard\test_uvicorn.py`
2. **Frontend Authentication Headers**: The frontend calls backend services using a hardcoded token as seen in `f:\D_backup\Work\OneBoard\frontend\src\services\api.js` (lines 4-7):
   ```javascript
   const getHeaders = () => ({
       'Content-Type': 'application/json',
       'Authorization': 'Bearer oneboard_admin_secret'
   });
   ```
3. **Backend API Key Validation**: The backend auth mechanism resides in `f:\D_backup\Work\OneBoard\backend\auth.py` (lines 9-24):
   ```python
   DEV_TOKEN = os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")

   def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
       if credentials.scheme != "Bearer":
           ...
       if credentials.credentials != DEV_TOKEN:
           ...
   ```
4. **Cascade Project Deletion Endpoint**: The backend supports project deletion at `f:\D_backup\Work\OneBoard\backend\main.py` (lines 182-238):
   ```python
   @app.delete("/projects/{project_id}")
   def delete_project(project_id: int, db: Session = Depends(get_db)):
       ...
       # Deletes workspace directory, tasks, milestones, logs, constitutions, artifacts, and project itself.
   ```

---

## 2. Logic Chain
- **E2E Directory Setup**: Since `e2e_tests/` does not exist, it must be created as defined in `plan.md`. The temporary root-level scripts are not using a robust framework like `pytest` or `playwright`, so they should remain untouched or archived.
- **Required Packages**: Since the testing framework uses Python + Playwright, we need `pytest` as the test runner, `playwright` for core browser automation, and `pytest-playwright` to integrate them seamlessly. Because the tests will need to interact directly with the backend API to setup test states and trigger cleanups (independent of the frontend DOM), we also need `requests` (already present and used in root scripts). Lastly, `python-dotenv` is recommended to configure environment parameters (URLs, credentials).
- **Authentication Strategy**: Since the frontend hardcodes `'Authorization': 'Bearer oneboard_admin_secret'`, any direct API calls made during tests must supply the same header. This should be encapsulated in an `api_client` fixture in `conftest.py`.
- **Database Cleanup Mechanism**: Running E2E tests leaves orphaned projects in the database. Using the backend's custom `DELETE /projects/{project_id}` endpoint in a pytest yield fixture (`temp_project`) will automatically clean up created projects after test execution.
- **Pre-flight Checks Implementation**:
  - Health checks and project listing endpoints can be validated using the `api_client` fixture.
  - Page load validation is handled by Playwright's `goto` and locator-based assertions.
  - Console errors and uncaught exceptions (DevTools) can be monitored programmatically by binding event listeners (`page.on("pageerror", ...)` and `page.on("console", ...)`) during the browser session.

---

## 3. Caveats
- **Local Dev Server Execution**: E2E tests assume that both the backend FastAPI server (`http://localhost:8000`) and the Vite dev frontend (`http://localhost:5173`) are already running. If they are not running, the pre-flight checks will fail immediately.
- **External Network Access**: Under CODE_ONLY constraints, no external services (e.g., pulling a new LLM model via Ollama) will be available. Local mock/fake behaviors or pre-installed local models must be assumed if setting up subsequent milestones.

---

## 4. Conclusion
We recommend the following implementation files for Milestone 1:

### Proposed `e2e_tests/requirements.txt`
```text
pytest>=8.0.0
playwright>=1.40.0
pytest-playwright>=0.4.0
requests>=2.31.0
python-dotenv>=1.0.0
```

### Proposed `e2e_tests/conftest.py`
```python
import os
import pytest
import requests
from typing import Generator, Dict, Any

# Load environment variables if .env file exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

@pytest.fixture(scope="session")
def base_url() -> str:
    """Returns the frontend base URL."""
    return os.getenv("FRONTEND_URL", "http://localhost:5173")

@pytest.fixture(scope="session")
def api_url() -> str:
    """Returns the backend API URL."""
    return os.getenv("BACKEND_URL", "http://localhost:8000")

@pytest.fixture(scope="session")
def admin_token() -> str:
    """Returns the admin authorization token."""
    return os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")

@pytest.fixture(scope="session")
def api_headers(admin_token) -> Dict[str, str]:
    """Returns default headers for backend API requests."""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }

class APIClient:
    """Helper class to interact with OneBoard backend API directly."""
    def __init__(self, api_url: str, headers: Dict[str, str]):
        self.api_url = api_url.rstrip('/')
        self.headers = headers

    def get(self, path: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.api_url}{path}", headers=self.headers, **kwargs)

    def post(self, path: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(f"{self.api_url}{path}", headers=self.headers, json=json, **kwargs)

    def put(self, path: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(f"{self.api_url}{path}", headers=self.headers, json=json, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return requests.delete(f"{self.api_url}{path}", headers=self.headers, **kwargs)

@pytest.fixture(scope="session")
def api_client(api_url, api_headers) -> APIClient:
    """Fixture providing an instance of APIClient."""
    return APIClient(api_url, api_headers)

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Override playwright browser context arguments."""
    return {
        **browser_context_args,
        "viewport": {
            "width": 1280,
            "height": 720,
        },
    }

@pytest.fixture
def temp_project(api_client) -> Generator[Dict[str, Any], None, None]:
    """
    Creates a temporary project for tests that require a pre-existing project.
    Cleans up the project automatically after the test finishes.
    """
    project_name = f"E2E Temp Project {int(os.getpid())}"
    payload = {
        "name": project_name,
        "description": "Temporary project created for automated E2E testing."
    }
    
    response = api_client.post("/projects/", json=payload)
    assert response.status_code == 200, f"Failed to create temp project: {response.text}"
    project_data = response.json()
    
    yield project_data
    
    project_id = project_data.get("id")
    if project_id:
        del_resp = api_client.delete(f"/projects/{project_id}")
        if del_resp.status_code != 200:
            print(f"Teardown Warning: Failed to delete project {project_id}: {del_resp.text}")
```

### Proposed `e2e_tests/test_preflight.py`
```python
import pytest
from playwright.sync_api import Page, expect

def test_0_1_backend_health(api_client):
    """
    TASK 0.1  GET http://localhost:8000/
      ASSERT: response 200, body contains {"status":"ok"}
    """
    response = api_client.get("/")
    assert response.status_code == 200, f"Backend healthcheck failed: {response.text}"
    data = response.json()
    assert data.get("status") == "ok", f"Expected 'status': 'ok', got: {data}"

def test_0_2_backend_projects_list(api_client):
    """
    TASK 0.2  GET http://localhost:8000/projects/
      ASSERT: response 200, body is a JSON array
    """
    response = api_client.get("/projects/")
    assert response.status_code == 200, f"Failed to fetch projects list: {response.text}"
    data = response.json()
    assert isinstance(data, list), f"Expected list of projects, got: {type(data)}"

def test_0_3_frontend_page_load(page: Page, base_url: str):
    """
    TASK 0.3  Navigate to http://localhost:5173
      ASSERT: page title visible, "Active Projects" h1 present in DOM
    """
    page.goto(base_url)
    h1_locator = page.locator("h1:has-text('Active Projects')")
    expect(h1_locator).to_be_visible(timeout=5000)
    
    title = page.title()
    assert title != "", "Page title is empty"

def test_0_4_no_uncaught_console_errors(page: Page, base_url: str):
    """
    TASK 0.4  Open browser DevTools console — confirm no uncaught errors on load
    """
    errors = []
    
    # Track uncaught javascript exceptions
    page.on("pageerror", lambda err: errors.append(f"Uncaught Exception: {err.message}"))
    
    # Track console errors
    page.on("console", lambda msg: errors.append(f"Console Error: {msg.text}") if msg.type == "error" else None)
    
    # Navigate
    page.goto(base_url)
    
    # Wait for the main page to load
    page.locator("h1:has-text('Active Projects')").wait_for(state="visible", timeout=5000)
    
    assert len(errors) == 0, f"Detected errors during load:\n" + "\n".join(errors)
```

---

## 5. Verification Method
1. **Initialize Directory Structure**: Create `e2e_tests` directory.
2. **Install Dependencies**:
   ```bash
   pip install -r e2e_tests/requirements.txt
   playwright install
   ```
3. **Execute Pre-flight Checks**: Run the tests using pytest:
   ```bash
   pytest e2e_tests/test_preflight.py -v
   ```
4. **Invalidation Conditions**:
   - The test runner environment is missing python-dotenv, requests, pytest, or playwright dependencies.
   - The backend service on port 8000 or the frontend service on port 5173 is offline.
   - The browser instance throws an uncaught script exception during page load (which triggers the `test_0_4_no_uncaught_console_errors` failure).
