import pytest
from uuid import UUID

pytestmark = pytest.mark.integration


def test_get_factories(auth_client):
    """Test getting all factories."""
    response = auth_client.get("/api/v1/factories")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    assert data[0]["name"] == "Ice Cream Factory 1"
    assert data[1]["name"] == "Tissue Factory"


def test_get_factory_by_id(auth_client):
    """Test getting a specific factory."""
    response = auth_client.get("/api/v1/factories/1")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Ice Cream Factory 1"
    assert data["code"] == "IC-001"


def test_get_factory_not_found(auth_client):
    """Test getting a non-existent factory."""
    response = auth_client.get("/api/v1/factories/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Factory not found"


def test_create_factory(auth_client, mock_factory):
    """Test creating a new factory."""
    response = auth_client.post("/api/v1/factories", json=mock_factory)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == mock_factory["name"]
    assert data["code"] == mock_factory["code"]
    assert UUID(data["id"])