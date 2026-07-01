# Original User Request

## Initial Request — 2026-07-01T06:55:00Z

# Teamwork Project Prompt — Draft

> Status: Launched.
> Goal: Craft prompt → get user approval → delegate to teamwork_preview

Implement an automated End-to-End test suite based on the exact test cases outlined in `C:\Users\prana\.gemini\antigravity\brain\0a43ce8e-cc76-4ed1-aca6-0c53c17e63d1\oneboard_agent_test_spec.md` to verify the OneBoard UI and Backend lifecycle flows.

Working directory: f:\D_backup\Work\OneBoard\e2e_tests
Integrity mode: development

## Requirements

### R1. E2E Test Suite
Implement the test suite using Python and Playwright. The script(s) must cover the atomic steps and assertions defined in Sections 0 through 7 of the specification.

### R2. Test Environment
The test suite must assume that the frontend Vite server is already running on `http://localhost:5173` and the backend FastAPI server is running on `http://localhost:8000`. Do not attempt to start or stop the servers programmatically.

## Acceptance Criteria

### Verification
- [ ] A programmatic verification mechanism exists (e.g., executing `pytest` or `python main_test.py`).
- [ ] When the target servers are active, running the test suite completes successfully and reports the results for all specified test cases.
- [ ] The test script correctly utilizes Playwright to verify the specific DOM elements and network requests dictated by the specification.
