# PROJECT: OneBoard E2E Test Suite Implementation

## Architecture
- **Language & Framework**: Python, Playwright, pytest.
- **Base Directory**: `f:\D_backup\Work\OneBoard\e2e_tests`.
- **Target URL**:
  - Frontend: `http://localhost:5173`
  - Backend: `http://localhost:8000`
- **Auth Configuration**: Bearer token `oneboard_admin_secret`.
- **Test Structure**:
  - `conftest.py`: Playwright fixtures, authorization, base URL, API client helper.
  - `test_preflight.py`: Pre-flight verification (Section 0).
  - `test_dashboard.py`: Dashboard mini task lists (Section 1).
  - `test_governance.py`: Discovery & Ratification phases (Sections 2 & 3).
  - `test_execution.py`: Execution & Completed phases (Sections 4 & 5).
  - `test_lifecycle.py`: Canonical full lifecycle flow (Section 6).
  - `test_negative.py`: Negative and edge case flows (Section 7).

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| 1 | Test Infra Setup | Setup `e2e_tests/` directory, dependencies, pre-flight checks (Section 0) | None | IN_PROGRESS |
| 2 | Dashboard Tests | Implement Dashboard mini task list tests (Section 1) | M1 | PLANNED |
| 3 | Governance Tests | Implement Discovery & Board Ratification tests (Sections 2 & 3) | M1 | PLANNED |
| 4 | Execution Tests | Implement Execution & Completed phase tests (Sections 4 & 5) | M1 | PLANNED |
| 5 | Full Lifecycle Test | Implement canonical E2E full lifecycle test (Section 6) | M2, M3, M4 | PLANNED |
| 6 | Edge & Negative Tests | Implement negative & boundary case tests (Section 7) | M1 | PLANNED |

## Interface Contracts
- Tests must be runnable via `pytest` command from the `e2e_tests/` directory.
- Frontend Vite server at `http://localhost:5173` and backend FastAPI at `http://localhost:8000` must be assumed running.
- Network interception must be used to inspect API payloads (POST /projects/, DELETE /projects/{id}, etc.) to ensure DOM actions trigger correct endpoints.

## Code Layout
```
f:\D_backup\Work\OneBoard\e2e_tests/
├── requirements.txt
├── conftest.py
├── test_preflight.py
├── test_dashboard.py
├── test_governance.py
├── test_execution.py
├── test_lifecycle.py
└── test_negative.py
```
