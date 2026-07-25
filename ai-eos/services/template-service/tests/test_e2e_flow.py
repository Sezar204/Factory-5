import pytest
import time

pytestmark = pytest.mark.e2e


def test_full_decision_flow(auth_client):
    """Test the full decision lifecycle."""
    
    # 1. Create Decision
    decision_data = {
        "title": "E2E Test Decision",
        "description": "Decision for end-to-end testing",
        "priority": "p2",
        "source": "user",
        "confidence_score": 85.0
    }
    response = auth_client.post("/api/v1/factories/1/decisions", json=decision_data)
    assert response.status_code == 200
    decision = response.json()
    decision_id = decision["id"]
    print(f"✅ 1. Decision created: {decision_id}")
    
    # 2. Get Decision
    response = auth_client.get(f"/api/v1/factories/1/decisions/{decision_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == decision_data["title"]
    print(f"✅ 2. Decision retrieved")
    
    # 3. Approve Decision
    response = auth_client.post(
        f"/api/v1/factories/1/decisions/{decision_id}/approve?approved_by=admin"
    )
    assert response.status_code == 200
    print(f"✅ 3. Decision approved")
    
    # 4. Get Recommendations
    response = auth_client.get("/api/v1/factories/1/recommendations")
    assert response.status_code == 200
    recommendations = response.json()
    print(f"✅ 4. {len(recommendations)} recommendations found")
    
    # 5. Get Tasks
    response = auth_client.get("/api/v1/factories/1/tasks")
    assert response.status_code == 200
    tasks = response.json()
    print(f"✅ 5. {len(tasks)} tasks found")
    
    print("\n🎉 Full decision flow completed successfully!")


def test_full_import_flow(auth_client):
    """Test the full import lifecycle."""
    
    # 1. Download Template
    response = auth_client.get("/api/v1/factories/1/import/template?template_type=products")
    assert response.status_code == 200
    print(f"✅ 1. Template downloaded")
    
    # 2. Execute Rules
    context = {
        "inventory_level": 1200,
        "quality_score": 92,
        "production_output": 85,
        "machine_uptime": 88
    }
    response = auth_client.post("/api/v1/factories/1/rules/execute", json=context)
    assert response.status_code == 200
    print(f"✅ 2. Rules executed")
    
    # 3. Get Alerts
    response = auth_client.get("/api/v1/factories/1/alerts")
    assert response.status_code == 200
    alerts = response.json()
    print(f"✅ 3. {len(alerts)} alerts found")
    
    # 4. Acknowledge Alert
    if alerts:
        alert_id = alerts[0]["id"]
        response = auth_client.post(f"/api/v1/factories/1/alerts/{alert_id}/acknowledge")
        assert response.status_code == 200
        print(f"✅ 4. Alert {alert_id} acknowledged")
    
    print("\n🎉 Full import flow completed successfully!")


def test_full_audit_flow(auth_client):
    """Test the full audit flow."""
    
    # 1. Create a decision to generate audit log
    decision_data = {
        "title": "Audit Test Decision",
        "description": "Decision for audit testing",
        "priority": "p2",
        "source": "user"
    }
    response = auth_client.post("/api/v1/factories/1/decisions", json=decision_data)
    assert response.status_code == 200
    print(f"✅ 1. Decision created for audit")
    
    # Wait for audit logs
    time.sleep(0.5)
    
    # 2. Get Audit Logs
    response = auth_client.get("/api/v1/factories/1/audit/logs?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    print(f"✅ 2. {len(data['items'])} audit logs found")
    
    # 3. Check that the create action is logged
    create_logs = [log for log in data["items"] if log["action"] == "POST"]
    assert len(create_logs) >= 1
    print(f"✅ 3. Create action logged")
    
    # 4. Filter by entity type
    response = auth_client.get("/api/v1/factories/1/audit/logs?entity_type=decisions")
    assert response.status_code == 200
    data = response.json()
    print(f"✅ 4. {len(data['items'])} decision logs found")
    
    print("\n🎉 Full audit flow completed successfully!")