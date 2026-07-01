import os
import pytest
import requests
from typing import Generator, Dict, Any

# Load environment variables if python-dotenv is installed
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

@pytest.fixture(scope="session")
def frontend_url() -> str:
    """Returns the frontend base URL."""
    return os.getenv("E2E_FRONTEND_URL", "http://localhost:5173")

@pytest.fixture(scope="session")
def backend_url() -> str:
    """Returns the backend API URL."""
    return os.getenv("E2E_BACKEND_URL", "http://localhost:8000")

@pytest.fixture(scope="session")
def admin_token() -> str:
    """Returns the admin authorization token."""
    return os.getenv("ONEBOARD_API_KEY", "oneboard_admin_secret")

class APIClient:
    """Helper client using requests to interact with backend endpoints during E2E tests."""
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.get(f"{self.base_url}/{endpoint.lstrip('/')}", headers=self.headers, **kwargs)

    def post(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.post(f"{self.base_url}/{endpoint.lstrip('/')}", headers=self.headers, json=json, **kwargs)

    def put(self, endpoint: str, json: Any = None, **kwargs) -> requests.Response:
        return requests.put(f"{self.base_url}/{endpoint.lstrip('/')}", headers=self.headers, json=json, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return requests.delete(f"{self.base_url}/{endpoint.lstrip('/')}", headers=self.headers, **kwargs)

@pytest.fixture(scope="session")
def api_client(backend_url, admin_token) -> APIClient:
    """Provides a configured backend API client."""
    return APIClient(backend_url, admin_token)

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, frontend_url) -> dict:
    """Override Playwright browser context arguments to set base URL and viewport."""
    return {
        **browser_context_args,
        "base_url": frontend_url,
        "viewport": {"width": 1280, "height": 720}
    }

@pytest.fixture
def page_errors() -> list:
    """Stores console errors and uncaught exceptions during a test."""
    return []

@pytest.fixture
def page(context, page_errors) -> Generator[Any, None, None]:
    """Overrides default page fixture to inject console/exception tracking."""
    page = context.new_page()

    # Capture page-level uncaught exceptions
    page.on("pageerror", lambda err: page_errors.append(f"Uncaught Exception: {err}"))

    # Capture console error logs
    page.on("console", lambda msg: page_errors.append(f"Console Error: {msg.text}") if msg.type == "error" else None)

    yield page
    page.close()

@pytest.fixture
def temp_project(api_client) -> Generator[Dict[str, Any], None, None]:
    """
    Creates a temporary project for tests that require a pre-existing project.
    Cleans up the project automatically after the test finishes.
    """
    project_name = f"E2E Temp Project {os.getpid()}"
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
