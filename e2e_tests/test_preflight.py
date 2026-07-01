import pytest
from playwright.sync_api import Page, expect
try:
    from conftest import APIClient
except ImportError:
    from e2e_tests.conftest import APIClient


def test_0_1_backend_health(api_client: APIClient):
    """
    TASK 0.1: GET http://localhost:8000/
    ASSERT: response 200, contains {"status": "ok"}
    """
    response = api_client.get("/")
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}. Content: {response.text}"
    
    # Assert JSON response matches {"status": "ok", ...}
    data = response.json()
    assert data.get("status") == "ok", f"Expected 'status': 'ok' in response body, but got: {data}"

def test_0_2_backend_projects_list(api_client: APIClient):
    """
    TASK 0.2: GET http://localhost:8000/projects/
    ASSERT: response 200, body is a JSON array
    """
    response = api_client.get("/projects/")
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}. Content: {response.text}"
    
    # Assert response is a JSON list
    data = response.json()
    assert isinstance(data, list), f"Expected list of projects, but got: {type(data)}: {data}"

def test_0_3_frontend_page_load(page: Page, frontend_url: str):
    """
    TASK 0.3: Navigate to http://localhost:5173
    ASSERT: page title visible, "Active Projects" h1 present in DOM
    """
    page.goto("/")  # base_url is configured via browser_context_args fixture
    
    # Verify title is visible (non-empty)
    title = page.title()
    assert title != "", "Page title should not be empty"
    
    # Verify "Active Projects" h1 is visible in the DOM
    h1 = page.locator("h1:has-text('Active Projects')")
    expect(h1).to_be_visible(timeout=5000)

def test_0_4_no_uncaught_console_errors(page: Page, page_errors: list):
    """
    TASK 0.4: Open browser DevTools console — confirm no uncaught errors on load
    """
    # Navigate
    page.goto("/")
    
    # Wait for page load state to settle (network idle and active projects header)
    page.wait_for_load_state("networkidle")
    page.locator("h1:has-text('Active Projects')").wait_for(state="visible", timeout=5000)
    
    # Assert that no errors were caught in page_errors list
    assert len(page_errors) == 0, f"Detected errors during load:\n" + "\n".join(page_errors)
