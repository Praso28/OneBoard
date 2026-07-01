# Handoff Report: E2E Test Infrastructure & Preflight Review (Milestone 1)

## 1. Observation
- The E2E test files are located in `e2e_tests/`:
  - `requirements.txt`: Declares `pytest>=8.0.0`, `playwright>=1.40.0`, `pytest-playwright>=0.4.0`, `requests>=2.31.0`, and `python-dotenv>=1.0.0`.
  - `conftest.py`: Implements custom fixtures (`frontend_url`, `backend_url`, `admin_token`, `api_client`, `browser_context_args`, `page`, `page_errors`, and `temp_project`).
  - `test_preflight.py`: Implements four pytest functions corresponding to the specification's preflight requirements:
    - `test_0_1_backend_health`
    - `test_0_2_backend_projects_list`
    - `test_0_3_frontend_page_load`
    - `test_0_4_no_uncaught_console_errors`
- An attempt was made to run shell commands to verify python executable information, but the terminal command execution timed out waiting for user approval:
  `Permission prompt for action 'command' on target 'python -c "import sys; print(sys.executable); print(sys.version)"' timed out waiting for user response.`
  Thus, all verification is completed via rigorous static analysis.

## 2. Logic Chain
1. **Verification of Task 0.1**: `test_0_1_backend_health` sends a GET request to backend `/` and asserts the response has status code 200 and matches `{"status": "ok"}`. The backend `main.py` defines `@app.get("/")` returning `{"status": "ok", "message": "..."}`, which matches perfectly.
2. **Verification of Task 0.2**: `test_0_2_backend_projects_list` sends a GET request to `/projects/` and asserts that the response is a JSON list. The backend `main.py` defines `@app.get("/projects/")` returning a list of projects, which matches perfectly.
3. **Verification of Task 0.3**: `test_0_3_frontend_page_load` navigates to `/` and asserts that the page title is not empty and that the locator `h1:has-text('Active Projects')` is visible. The frontend page `Dashboard.jsx` contains `<h1>Active Projects</h1>` at line 77, which matches perfectly.
4. **Verification of Task 0.4**: `test_0_4_no_uncaught_console_errors` navigates to `/`, waits for the network to become idle and the header to load, and asserts that the length of `page_errors` is 0. The custom `page` fixture in `conftest.py` registers listeners for `pageerror` and `console` (type `error`), appending any messages to `page_errors`. This programmatically verifies DevTools console errors.
5. **No Integrity Violations**: All test logic interacts with live/local services and assertions correspond to real responses/DOM elements. No hardcoded results, mocked facades, or bypasses are present.

## 3. Caveats
- **Static Verification**: Live execution of the test suite was not possible due to command execution permissions timeout.
- **Default Port Dependency**: The suite defaults to `http://localhost:5173` for the frontend Vite server and `http://localhost:8000` for the backend FastAPI server. These can be overridden via `E2E_FRONTEND_URL` and `E2E_BACKEND_URL` environment variables.

## 4. Conclusion

### Review Summary

**Verdict**: APPROVE

### Findings

#### [Minor] Finding 1: Unused Parameter
- **What**: The parameter `frontend_url` is requested in `test_0_3_frontend_page_load`'s signature but is never referenced in the test logic.
- **Where**: `e2e_tests/test_preflight.py:33`
- **Why**: Cleanliness and code style quality.
- **Suggestion**: Remove `frontend_url` from `test_0_3_frontend_page_load` signature, as the base URL is already implicitly handled by Playwright via `browser_context_args`.

#### [Minor] Finding 2: Fragile Import Pattern from `conftest`
- **What**: `test_preflight.py` imports `APIClient` from `conftest` using a try-except fallback block solely for type-annotating `api_client`.
- **Where**: `e2e_tests/test_preflight.py:3-6` and `9`, `21`
- **Why**: Importing from `conftest.py` in test files is generally discouraged in pytest as it can lead to namespace and modularity issues.
- **Suggestion**: Remove `APIClient` type annotations from the test functions (e.g. use `api_client` instead of `api_client: APIClient`) and remove the import block. Pytest does not require type annotations to inject fixtures.

---

### Adversarial Challenge Summary

**Overall risk assessment**: LOW

### Challenges

#### [Medium] Challenge 1: Hardcoded Authorization Token Dependency
- **Assumption challenged**: The frontend and backend will always share the default auth token `"oneboard_admin_secret"`.
- **Attack scenario**: If the user changes `ONEBOARD_API_KEY` in the backend environment variables to a secure token, the direct API tests (using `api_client`) will automatically update because the fixture reads `ONEBOARD_API_KEY`. However, the frontend Vite app hardcodes the bearer token `'Authorization': 'Bearer oneboard_admin_secret'` in `frontend/src/services/api.js`. The E2E tests checking the frontend will load the page, but all API requests triggered by the page will fail with HTTP 401, causing `test_0_4_no_uncaught_console_errors` to fail.
- **Blast radius**: Breaks E2E frontend test flows when run against custom-secured backend deployments.
- **Mitigation**: Ensure that during testing, the backend is run with the default token, or compile/configure the frontend dynamically.

#### [Low] Challenge 2: Flakiness on Non-Critical Console Errors
- **Assumption challenged**: All console error events are fatal application errors.
- **Attack scenario**: If a non-fatal resource fails to load (e.g., an external script, font, stylesheet, or icon) due to transient network latency or browser blocking, it will emit a console error log. The `page` fixture captures this, and `test_0_4` will fail even if the application's core functionality is fully intact.
- **Blast radius**: Minor flakiness in automated test runs.
- **Mitigation**: If flakiness is observed, configure the listener in `conftest.py` to ignore minor resource-load warnings or external origin errors.

---

## 5. Verification Method
To independently verify the test suite:
1. Ensure Vite (frontend) and FastAPI (backend) servers are started and listening on ports 5173 and 8000 respectively.
2. Install Python E2E requirements:
   ```powershell
   pip install -r e2e_tests/requirements.txt
   ```
3. Install Playwright browser binaries:
   ```powershell
   playwright install chromium
   ```
4. Run the preflight test suite from the root directory:
   ```powershell
   pytest e2e_tests/test_preflight.py -v
   ```
5. **Invalidation condition**: Any test failures in `test_preflight.py`, syntax errors, or failing to import conftest.
