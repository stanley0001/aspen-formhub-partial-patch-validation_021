import pytest
from fastapi.testclient import TestClient

from formhub.main import create_app
from formhub.models import get_store


@pytest.fixture(autouse=True)
def reset_store():
    get_store().reset()
    yield
    get_store().reset()


@pytest.fixture
def client():
    app = create_app()
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture
def alice_token(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "alice123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture
def bob_token(client):
    response = client.post("/auth/login", json={"username": "bob", "password": "bob123"})
    assert response.status_code == 200
    return response.json()["token"]


@pytest.fixture
def auth_header():
    def _make(token):
        return {"Authorization": f"Bearer {token}"}

    return _make
