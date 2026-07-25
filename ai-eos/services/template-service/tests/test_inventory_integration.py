import pytest

pytestmark = pytest.mark.integration


def test_get_inventory(auth_client):
    """Test getting inventory items."""
    response = auth_client.get("/api/v1/factories/1/inventory")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 7
    assert data[0]["name"] == "Vanilla Ice Cream"


def test_get_inventory_item(auth_client):
    """Test getting a specific inventory item."""
    response = auth_client.get("/api/v1/factories/1/inventory/1")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Vanilla Ice Cream"
    assert data["quantity"] == 1250


def test_get_inventory_item_not_found(auth_client):
    """Test getting a non-existent inventory item."""
    response = auth_client.get("/api/v1/factories/1/inventory/999")
    assert response.status_code == 404