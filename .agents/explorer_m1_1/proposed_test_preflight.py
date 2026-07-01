import pytest
from conftest import APIHelper

def test_0_1_backend_health(api_client: APIHelper):
    """TASK 0.1: GET http://localhost:8000/
    ASSERT: response 200, body contains {"status":"ok"}
    """
    res = api_client.get_health()
    assert res.status_code == 200, f"Expected 200, got {res.status_code}. Response: {res.text}"
    data = res.json()
    assert data.get("status") == "ok", f"Expected status 'ok', got {data.get('status')}"

def test_0_2_backend_projects_list(api_client: APIHelper):
    """TASK 0.2: GET http://localhost:8000/projects/
    ASSERT: response 200, body is a JSON array
    """
    res = api_client.get_projects()
    assert res.status_code == 200, f"Expected 200, got {res.status_code}. Response: {res.text}"
    data = res.json()
    assert isinstance(data, list), f"Expected list (JSON array), got {type(data)}"

def test_0_3_and_0_4_frontend_load(page, page_errors):
    """TASK 0.3: Navigate to http://localhost:5173
    ASSERT: page title visible, "Active Projects" h1 present in DOM
    
    TASK 0.4: Open browser DevTools console — confirm no uncaught errors on load
    """
    # Go to frontend (base_url configured in browser_context_args fixture)
    page.goto("/")
    
    # Assert page title visible / non-empty
    title = page.title()
    assert title != "", "Page title should not be empty"
    
    # Assert "Active Projects" h1 is visible in the DOM
    h1 = page.locator("h1")
    assert h1.is_visible(), "h1 header should be visible"
    assert h1.inner_text() == "Active Projects", f"Expected h1 text 'Active Projects', got '{h1.inner_text()}'"
    
    # Assert no uncaught page errors or console errors occurred during page load
    assert len(page_errors) == 0, f"Uncaught console/page errors detected during load: {page_errors}"
