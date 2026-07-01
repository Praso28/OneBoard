import pytest
import httpx
from typing import Generator

@pytest.fixture(scope="session")
def backend_url() -> str:
    """Fixture providing backend base URL."""
    return "http://localhost:8000"

@pytest.fixture(scope="session")
def frontend_url() -> str:
    """Fixture providing frontend base URL."""
    return "http://localhost:5173"

@pytest.fixture(scope="session")
def admin_token() -> str:
    """Fixture providing admin authorization token."""
    return "oneboard_admin_secret"

@pytest.fixture(scope="session")
def auth_headers(admin_token: str) -> dict:
    """Fixture providing auth headers for API calls."""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }

class APIHelper:
    """Helper class to interact with backend endpoints directly during tests."""
    def __init__(self, base_url: str, headers: dict):
        self.base_url = base_url
        self.headers = headers
        self.client = httpx.Client(base_url=base_url, headers=headers, timeout=10.0)

    def get_health(self) -> httpx.Response:
        return self.client.get("/")

    def get_projects(self) -> httpx.Response:
        return self.client.get("/projects/")

    def create_project(self, name: str, description: str) -> httpx.Response:
        return self.client.post("/projects/", json={"name": name, "description": description})

    def delete_project(self, project_id: int) -> httpx.Response:
        return self.client.delete(f"/projects/{project_id}")

    def close(self):
        self.client.close()

@pytest.fixture(scope="session")
def api_client(backend_url: str, auth_headers: dict) -> Generator[APIHelper, None, None]:
    """Fixture providing an instance of APIHelper."""
    helper = APIHelper(backend_url, auth_headers)
    yield helper
    helper.close()

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, frontend_url: str) -> dict:
    """Override Playwright browser context arguments to set base URL and viewport."""
    return {
        **browser_context_args,
        "base_url": frontend_url,
        "viewport": {"width": 1280, "height": 720}
    }

@pytest.fixture
def page_errors(page) -> list:
    """Fixture to collect uncaught browser exceptions/console errors on the page."""
    errors = []
    # Listen to unhandled exceptions in the page
    page.on("pageerror", lambda err: errors.append(err))
    # Capture console error logs
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    return errors
