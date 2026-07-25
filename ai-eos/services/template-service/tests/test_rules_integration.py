import pytest

pytestmark = pytest.mark.integration


def test_get_rules(auth_client):
    """Test getting all rules."""
    response = auth_client.get("/api/v1/factories/1/rules")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    assert data[0]["name"] == "Low Inventory Alert"


def test_create_rule(auth_client, mock_rule):
    """Test creating a new rule."""
    response = auth_client.post("/api/v1/factories/1/rules", json=mock_rule)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Rule created"
    assert "rule_id" in data


def test_execute_rules(auth_client):
    """Test executing rules."""
    context = {
        "inventory_level": 500,
        "quality_score": 85,
        "production_output": 75,
        "machine_uptime": 82
    }
    response = auth_client.post("/api/v1/factories/1/rules/execute", json=context)
    assert response.status_code == 200
    data = response.json()
    assert "rules_executed" in data
    assert "results" in data


def test_get_alerts(auth_client):
    """Test getting alerts."""
    response = auth_client.get("/api/v1/factories/1/alerts")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    assert data[0]["title"] == "Low Stock Alert"