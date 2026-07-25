import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_auth_flow():
    # Login
    response = client.post("/api/v1/auth/login", 
        data={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get factories
    response = client.get("/api/v1/factories", headers=headers)
    assert response.status_code == 200
    
    # Get inventory
    response = client.get("/api/v1/factories/1/inventory", headers=headers)
    assert response.status_code == 200

def test_decision_flow():
    # Login
    response = client.post("/api/v1/auth/login", 
        data={"username": "admin", "password": "admin123"})
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create decision
    decision = {
        "title": "Test Decision",
        "description": "Integration test decision",
        "priority": "p2",
        "source": "user"
    }
    response = client.post("/api/v1/factories/1/decisions", 
        json=decision, headers=headers)
    assert response.status_code == 200
    
    # Transition decision
    response = client.post("/api/v1/factories/1/decisions/1/transition?new_status=approved", 
        headers=headers)
    assert response.status_code in [200, 400]  # If decision exists

def test_rules_engine():
    response = client.post("/api/v1/auth/login", 
        data={"username": "admin", "password": "admin123"})
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Execute rules
    context = {"inventory_level": 500, "quality_score": 85}
    response = client.post("/api/v1/factories/1/rules/execute", 
        json=context, headers=headers)
    assert response.status_code == 200
    assert "results" in response.json()