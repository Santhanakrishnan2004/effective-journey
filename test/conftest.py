import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import get_settings


@pytest.fixture
def client():
    settings = get_settings()
    return TestClient(app, headers={"X-API-Key": settings.api_key})