import pytest
from src.api.auth import _users

pytestmark = pytest.mark.integration


def test_login_success(client):
    """Test successful login."""
    response = client.post("/api/v1/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data


def test_login_failure(client):
    """Test login with invalid credentials."""
    response = client.post("/api/v1/auth/login",
        data={"username": "admin", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_get_current_user(client, test_token):
    """Test getting current user info."""
    response = client.get("/api/v1/auth/me",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert "roles" in data
    assert "factory_ids" in data


def test_protected_route_without_token(client):
    """Test accessing protected route without token."""
    response = client.get("/api/v1/factories")
    assert response.status_code == 401


def test_protected_route_with_token(client, test_token):
    """Test accessing protected route with token."""
    response = client.get("/api/v1/factories",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0