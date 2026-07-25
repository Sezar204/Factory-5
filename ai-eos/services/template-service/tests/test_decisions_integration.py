import pytest
from uuid import UUID

pytestmark = pytest.mark.integration


def test_get_decisions(auth_client):
    """Test getting all decisions."""
    response = auth_client.get("/api/v1/factories/1/decisions")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] == "Increase production of Vanilla Ice Cream"


def test_create_decision(auth_client, mock_decision):
    """Test creating a new decision."""
    response = auth_client.post("/api/v1/factories/1/decisions", json=mock_decision)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == mock_decision["title"]
    assert data["status"] == "detected"


def test_get_recommendations(auth_client):
    """Test getting recommendations."""
    response = auth_client.get("/api/v1/factories/1/recommendations")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] == "Increase Vanilla Ice Cream Production"


def test_get_tasks(auth_client):
    """Test getting tasks."""
    response = auth_client.get("/api/v1/factories/1/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["title"] == "Increase Line 1 Shift"