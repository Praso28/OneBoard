# Handoff Report: E2E Test Suite Infrastructure Setup (Milestone 1)

## 1. Observation
I investigated the codebase of `OneBoard` and verified the following:
* **E2E Test Directory Status**:
  * Tested folder `f:\D_backup\Work\OneBoard\e2e_tests` does not exist.
  * There are five root-level test scripts:
    * `f:\D_backup\Work\OneBoard\test_e2e.py`
    * `f:\D_backup\Work\OneBoard\test_e2e_2.py`
    * `f:\D_backup\Work\OneBoard\test_quick.py`
    * `f:\D_backup\Work\OneBoard\test_approve.py`
    * `f:\D_backup\Work\OneBoard\test_uvicorn.py`
  * These scripts verify core flow via Python standard `requests` calling API endpoints, but do not use pytest-playwright.
* **Authentication Configuration**:
  * Found that the bearer authorization token is configured in the backend auth validator `f:\D_backup\Work\OneBoard\backend\auth.py` at line 9:
    ```python
    DEV_TOKEN = os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")
    ```
  * Found that the frontend application hardcodes this auth token in headers inside `f:\D_backup\Work\OneBoard\frontend\src\services\api.js` at line 6:
    ```javascript
    const getHeaders = () => ({
        'Content-Type': 'application/json',
        'Authorization': 'Bearer oneboard_admin_secret'
    });
    ```
* **Base Target URLs**:
  * Backend API runs on `http://localhost:8000` (FastAPI).
  * Frontend runs on `http://localhost:5173` (Vite dev).

---

## 2. Logic Chain
Based on the observations:
1. Since the `e2e_tests` directory does not exist, it needs to be created under `f:\D_backup\Work\OneBoard\e2e_tests`.
2. Pytest and Playwright are specified as the framework. Hence, the required packages to run the suite must include `pytest`, `playwright`, `pytest-playwright`, `httpx` (for REST API communication), and `python-dotenv` (for configuring environment variables).
3. The auth token is `oneboard_admin_secret` or loaded from `ONEBOARD_API_KEY`.
4. In `conftest.py`, we need:
   - Configuration constants for `FRONTEND_URL`, `BACKEND_URL`, and `AUTH_TOKEN` (reading environment variables with fallback values).
   - An `api_client` fixture that automatically adds `Authorization: Bearer oneboard_admin_secret` headers for all backend requests.
   - A mechanism in the Playwright `page` fixture that listens to `pageerror` (uncaught exceptions) and `console` (error-level messages) events and appends them to a tracking list.
5. In `test_preflight.py`, the pre-flight checks (Section 0) can be implemented directly using `pytest` and the page/api fixtures.

---

## 3. Caveats
* **Assumed Environment**: We assume the frontend Vite server and backend FastAPI are running locally on their default ports. The test suite should allow overriding these via environment variables (`E2E_FRONTEND_URL`, `E2E_BACKEND_URL`, `ONEBOARD_API_KEY`).
* **Console Errors**: While testing for no uncaught console errors, some benign 3rd party resource loading failures could trigger console errors. Standard `pageerror` (uncaught runtime JS exceptions) is the most robust check. Both are tracked.

---

## 4. Conclusion
We recommend setting up Milestone 1 with the following structure:

### A. Recommended packages (`e2e_tests/requirements.txt`)
```text
pytest>=8.0.0
playwright>=1.40.0
pytest-playwright>=0.5.0
httpx>=0.27.0
python-dotenv>=1.0.0
```

### B. Proposed `e2e_tests/conftest.py` Structure
```python
import os
import pytest
from typing import Generator, List
import httpx
from playwright.sync_api import BrowserContext, Page

# Environment configuration
FRONTEND_URL = os.getenv("E2E_FRONTEND_URL", "http://localhost:5173")
BACKEND_URL = os.getenv("E2E_BACKEND_URL", "http://localhost:8000")
AUTH_TOKEN = os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")

class APIClient:
    """Helper client for backend API interactions in E2E tests."""
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        # Keep client connection open for session duration
        self.client = httpx.Client(base_url=self.base_url, headers=self.headers, timeout=30.0)

    def get(self, endpoint: str, **kwargs):
        return self.client.get(endpoint, **kwargs)

    def post(self, endpoint: str, json=None, **kwargs):
        return self.client.post(endpoint, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs):
        return self.client.delete(endpoint, **kwargs)
        
    def close(self):
        self.client.close()

@pytest.fixture(scope="session")
def api_client() -> Generator[APIClient, None, None]:
    """Provides a configured backend API client."""
    client = APIClient(BACKEND_URL, AUTH_TOKEN)
    yield client
    client.close()

@pytest.fixture
def page_errors() -> List[str]:
    """Stores console errors and uncaught exceptions during a test."""
    return []

@pytest.fixture
def page(context: BrowserContext, page_errors: List[str]) -> Generator[Page, None, None]:
    """Overrides default page fixture to inject console/exception tracking."""
    page = context.new_page()

    # Capture page-level uncaught exceptions
    page.on("pageerror", lambda err: page_errors.append(f"Uncaught Exception: {err}"))

    # Capture console error logs
    page.on("console", lambda msg: page_errors.append(f"Console Error: {msg.text}") if msg.type == "error" else None)

    yield page
    page.close()
```

### C. Proposed `e2e_tests/test_preflight.py` Structure
```python
import pytest
from conftest import FRONTEND_URL, APIClient
from playwright.sync_api import Page, expect

def test_0_1_backend_root_health(api_client: APIClient):
    """TASK 0.1: GET http://localhost:8000/
    ASSERT: response 200, body contains {"status":"ok"}
    """
    res = api_client.get("/")
    assert res.status_code == 200
    data = res.json()
    assert data.get("status") == "ok"

def test_0_2_backend_projects_list(api_client: APIClient):
    """TASK 0.2: GET http://localhost:8000/projects/
    ASSERT: response 200, body is a JSON array
    """
    res = api_client.get("/projects/")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)

def test_0_3_frontend_navigation(page: Page):
    """TASK 0.3: Navigate to http://localhost:5173
    ASSERT: page title visible, "Active Projects" h1 present in DOM
    """
    page.goto(FRONTEND_URL)
    
    # Assert header "Active Projects" is present and visible
    h1 = page.locator("h1")
    expect(h1).to_contain_text("Active Projects")
    expect(h1).to_be_visible()

def test_0_4_no_uncaught_errors_on_load(page: Page, page_errors: list):
    """TASK 0.4: Open browser DevTools console — confirm no uncaught errors on load"""
    page.goto(FRONTEND_URL)
    # Wait for page load state to settle
    page.wait_for_load_state("networkidle")
    
    # Assert that no errors were caught in the logs
    assert len(page_errors) == 0, f"Uncaught errors/exceptions found on load: {page_errors}"
```

---

## 5. Verification Method
The E2E Test Suite structure can be verified by:
1. Creating the files in `e2e_tests/` as specified.
2. Running the services (FastAPI on 8000 and Vite on 5173).
3. Installing requirements:
   ```bash
   pip install -r e2e_tests/requirements.txt
   playwright install chromium
   ```
4. Executing the test suite command:
   ```bash
   pytest e2e_tests/test_preflight.py -v
   ```
5. Invalidation condition: If the tests do not pass or if `test_preflight.py` is unable to import `conftest` correctly.
