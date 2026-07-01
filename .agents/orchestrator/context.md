# Context Tracker

## Targets
- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- Database: SQLite file `f:\D_backup\Work\OneBoard\backend\oneboard_v2.db` or similar
- Base Directory for test suite: `f:\D_backup\Work\OneBoard\e2e_tests`

## Tasks & Specs
- Standard Python + Playwright + pytest environment.
- Verification must ensure DOM components, CSS selectors, states, API endpoints, NATS transitions, and WS messages are correct.
- Pre-flight checks must verify if backend and frontend are already running.
