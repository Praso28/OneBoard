# Handoff Report: E2E Test Suite Infrastructure Setup (Milestone 1)

## 1. Observation
- The folder `f:\D_backup\Work\OneBoard\e2e_tests` does not currently exist.
- Multiple individual test scripts exist in the project root: `test_approve.py`, `test_e2e.py`, `test_e2e_2.py`, `test_quick.py`, `test_uvicorn.py`. These scripts use the synchronous `requests` library to trigger the backend API directly.
- The backend authentication token is defined in `backend/auth.py` as:
  ```python
  DEV_TOKEN = os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")
  ```
- The frontend client sends the auth token automatically for all requests, as seen in `frontend/src/services/api.js`:
  ```javascript
  const getHeaders = () => ({
      'Content-Type': 'application/json',
      'Authorization': 'Bearer oneboard_admin_secret'
  });
  ```
- The backend root endpoint `/` returns:
  ```python
  @app.get("/")
  def read_root():
      return {"status": "ok", "message": "OneBoard Autonomous Project Runtime is running"}
  ```
- Section 0 Pre-flight Checklist specifies four tasks:
  1. `TASK 0.1`: `GET http://localhost:8000/` -> response 200, contains `{"status":"ok"}`.
  2. `TASK 0.2`: `GET http://localhost:8000/projects/` -> response 200, JSON array.
  3. `TASK 0.3`: Navigate to `http://localhost:5173` -> page title visible, "Active Projects" h1 in DOM.
  4. `TASK 0.4`: Open browser DevTools console — confirm no uncaught errors on load.

## 2. Logic Chain
- Since the plan requires running test suites via `pytest` under `e2e_tests/`, we must establish a dedicated directory `e2e_tests/` with `requirements.txt`, `conftest.py`, and `test_preflight.py`.
- To enable both UI tests and direct API validations, the E2E dependencies must include `pytest`, `playwright`, `pytest-playwright`, and `httpx` (for clean async/sync HTTP client support).
- To keep the test code clean and avoid repeating authorization headers and API endpoints, a custom `APIHelper` should be defined in `conftest.py` that wraps `httpx.Client` and initializes it with the token `oneboard_admin_secret`.
- To satisfy `TASK 0.4` programmatically, we can hook into Playwright's page events: `page.on("pageerror", ...)` (uncaught exceptions) and `page.on("console", ...)` (console error messages) using a pytest fixture `page_errors` that returns a list of caught errors. If the list is not empty, the preflight test should fail.

## 3. Caveats
- Assumes that backend FastAPI server is running on `http://localhost:8000` and frontend Vite dev server is running on `http://localhost:5173`.
- Assumes no other auth flows (like cookies or external OAuth) are implemented other than the `oneboard_admin_secret` token.

## 4. Conclusion
We have generated the proposed files in `f:\D_backup\Work\OneBoard\.agents\explorer_m1_1\`:
1. `proposed_requirements.txt` - Python packages for E2E infrastructure.
2. `proposed_conftest.py` - Fixtures for `backend_url`, `frontend_url`, `api_client` (using custom `APIHelper`), and browser context configuration.
3. `proposed_test_preflight.py` - Implementation of the 4 preflight tasks.

These files are fully ready to be copied into the `e2e_tests/` folder.

## 5. Verification Method
To verify the setup:
1. Create folder `f:\D_backup\Work\OneBoard\e2e_tests`.
2. Copy the proposed files to the target locations:
   - `proposed_requirements.txt` -> `e2e_tests/requirements.txt`
   - `proposed_conftest.py` -> `e2e_tests/conftest.py`
   - `proposed_test_preflight.py` -> `e2e_tests/test_preflight.py`
3. Run the following command to install dependencies:
   ```powershell
   pip install -r e2e_tests/requirements.txt
   playwright install
   ```
4. Start both servers:
   - Backend: `uvicorn backend.main:app --port 8000`
   - Frontend: `npm run dev` (running on `http://localhost:5173`)
5. Run the preflight test suite from the root directory:
   ```powershell
   pytest e2e_tests/test_preflight.py
   ```
6. The test run must pass with 3 tests passing.
