"""Phase 1 — migration acceptance tests.

Covers the behavior introduced by the persistence migration:
- Operational Model endpoints now backed by the repository
- Alert acknowledge/resolve lifecycle
- Decision transition/approve lifecycle (Human-in-the-Loop)
- Recommendation accept/reject -> decision creation
- Task lifecycle
- Cross-factory isolation at the API level for migrated entities
"""

import pytest

pytestmark = pytest.mark.integration


# ---------------- Operational Model ----------------

def test_operational_model_lifecycle(auth_client):
    r = auth_client.get("/api/v1/factories/1/operational-model")
    assert r.status_code == 200
    model = r.json()
    assert model["version"] >= 1
    assert "demand_profile" in model
    assert "supply_chain" in model

    r = auth_client.post("/api/v1/factories/1/operational-model/regenerate")
    assert r.status_code == 200
    assert r.json()["message"] == "Model regenerated"
    regenerated_version = r.json()["version"]

    r = auth_client.get("/api/v1/factories/1/operational-model")
    assert r.json()["version"] == regenerated_version

    r = auth_client.post(
        "/api/v1/factories/1/operational-model/constraints",
        json={"type": "labor", "description": "Shift shortage", "value": 2,
              "unit": "workers", "severity": "low"},
    )
    assert r.status_code == 200
    assert r.json()["version"] == regenerated_version + 1


def test_operational_model_404_for_unknown_factory(auth_client):
    r = auth_client.get("/api/v1/factories/999/operational-model")
    assert r.status_code == 404


# ---------------- Alerts lifecycle ----------------

def test_alert_acknowledge_and_resolve(auth_client):
    r = auth_client.get("/api/v1/factories/1/alerts?status=active")
    assert r.status_code == 200
    active = r.json()
    assert len(active) >= 1
    alert_id = active[0]["id"]

    r = auth_client.post(f"/api/v1/factories/1/alerts/{alert_id}/acknowledge")
    assert r.status_code == 200

    r = auth_client.post(f"/api/v1/factories/1/alerts/{alert_id}/resolve?notes=handled")
    assert r.status_code == 200

    # Now visible under resolved
    r = auth_client.get("/api/v1/factories/1/alerts?status=resolved")
    assert any(a["id"] == alert_id for a in r.json())


def test_alert_error_codes(auth_client):
    r = auth_client.post("/api/v1/factories/1/alerts/not-a-uuid/acknowledge")
    assert r.status_code == 400

    r = auth_client.post(
        "/api/v1/factories/1/alerts/00000000-0000-0000-0000-000000000000/acknowledge"
    )
    assert r.status_code == 404


# ---------------- Rule CRUD lifecycle ----------------

def test_rule_update_and_delete(auth_client):
    payload = {
        "name": "Temporary Rule",
        "description": "Created in test",
        "type": "alert",
        "severity": "low",
        "status": "active",
        "conditions": [{"field": "x", "operator": ">", "value": 1}],
        "actions": [],
        "is_active": True,
        "priority": 9,
    }
    r = auth_client.post("/api/v1/factories/1/rules", json=payload)
    assert r.status_code == 200
    rule_id = r.json()["rule_id"]

    payload["description"] = "Updated description"
    r = auth_client.put(f"/api/v1/factories/1/rules/{rule_id}", json=payload)
    assert r.status_code == 200
    assert r.json()["message"] == "Rule updated"

    r = auth_client.get("/api/v1/factories/1/rules/all")
    rule = next(x for x in r.json() if x["id"] == rule_id)
    assert rule["description"] == "Updated description"

    r = auth_client.delete(f"/api/v1/factories/1/rules/{rule_id}")
    assert r.status_code == 200
    r = auth_client.get("/api/v1/factories/1/rules/all")
    assert all(x["id"] != rule_id for x in r.json())


# ---------------- Decision lifecycle ----------------

def test_decision_transition_validation(auth_client):
    # Malformed id -> 400
    r = auth_client.post("/api/v1/factories/1/decisions/not-a-uuid/transition?new_status=approved")
    assert r.status_code == 400

    # Well-formed but unknown id -> 404
    r = auth_client.post(
        "/api/v1/factories/1/decisions/00000000-0000-0000-0000-000000000000/transition?new_status=approved"
    )
    assert r.status_code == 404

    # Illegal transition (detected -> approved directly) -> 400
    r = auth_client.post("/api/v1/factories/1/decisions", json={
        "title": "Lifecycle Check", "description": "d", "priority": "p3", "source": "user",
    })
    assert r.status_code == 200
    decision_id = r.json()["id"]
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/transition?new_status=approved")
    assert r.status_code == 400


def test_decision_full_lifecycle(auth_client):
    r = auth_client.post("/api/v1/factories/1/decisions", json={
        "title": "Full Lifecycle", "description": "d", "priority": "p2", "source": "user",
    })
    assert r.status_code == 200
    decision_id = r.json()["id"]
    assert r.json()["status"] == "detected"

    # Approve walks the legal path (human review+approve in one action)
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/approve?approved_by=admin")
    assert r.status_code == 200

    r = auth_client.get(f"/api/v1/factories/1/decisions/{decision_id}")
    decision = r.json()
    assert decision["status"] == "approved"
    assert decision["approved_by"] == "admin"
    assert decision["reviewed_by"] == "admin"

    # Continue to execution
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/transition?new_status=executing")
    assert r.status_code == 200
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/transition?new_status=completed")
    assert r.status_code == 200
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/transition?new_status=evaluated")
    assert r.status_code == 200
    r = auth_client.post(f"/api/v1/factories/1/decisions/{decision_id}/transition?new_status=closed")
    assert r.status_code == 200

    r = auth_client.get(f"/api/v1/factories/1/decisions/{decision_id}")
    assert r.json()["status"] == "closed"


# ---------------- Recommendation & Task flows ----------------

def test_recommendation_accept_creates_decision(auth_client):
    r = auth_client.post("/api/v1/factories/1/recommendations", json={
        "title": "Rec for accept", "description": "d", "confidence": 77.0,
        "reasoning": "because",
    })
    assert r.status_code == 200
    rec_id = r.json()["id"]

    r = auth_client.post(f"/api/v1/factories/1/recommendations/{rec_id}/accept")
    assert r.status_code == 200
    decision_id = r.json()["decision_id"]

    # The created decision is pending for a human (not auto-executed)
    r = auth_client.get(f"/api/v1/factories/1/decisions/{decision_id}")
    assert r.status_code == 200
    assert r.json()["status"] == "generated"

    # Second accept must fail
    r = auth_client.post(f"/api/v1/factories/1/recommendations/{rec_id}/accept")
    assert r.status_code == 400


def test_recommendation_reject(auth_client):
    r = auth_client.post("/api/v1/factories/1/recommendations", json={
        "title": "Rec for reject", "description": "d", "confidence": 55.0,
        "reasoning": "because",
    })
    assert r.status_code == 200
    rec_id = r.json()["id"]

    r = auth_client.post(f"/api/v1/factories/1/recommendations/{rec_id}/reject?reason=too%20risky")
    assert r.status_code == 200


def test_task_lifecycle(auth_client):
    r = auth_client.post("/api/v1/factories/1/tasks", json={
        "title": "Test task lifecycle", "description": "d", "priority": "p2",
    })
    assert r.status_code == 200
    task_id = r.json()["id"]

    # Illegal: complete before start
    r = auth_client.post(f"/api/v1/factories/1/tasks/{task_id}/complete")
    assert r.status_code == 400

    r = auth_client.post(f"/api/v1/factories/1/tasks/{task_id}/start")
    assert r.status_code == 200
    r = auth_client.post(f"/api/v1/factories/1/tasks/{task_id}/complete")
    assert r.status_code == 200
    r = auth_client.post(f"/api/v1/factories/1/tasks/{task_id}/verify?verified_by=admin")
    assert r.status_code == 200


# ---------------- Cross-factory isolation (API level) ----------------

def test_cross_factory_isolation(auth_client):
    # Create a second factory via the API
    r = auth_client.post("/api/v1/factories", json={
        "name": "Isolation Factory", "code": "ISO-001",
        "status": {
            "overall_health": "Healthy", "sales_status": "On Target",
            "production_status": "Running", "inventory_status": "Adequate",
            "purchasing_status": "On Track", "maintenance_status": "Scheduled",
        },
        "data_quality_score": 88.0,
    })
    assert r.status_code == 201
    factory_b = r.json()["id"]

    # Baseline counts for factory "1"
    decisions_before = len(auth_client.get("/api/v1/factories/1/decisions").json())
    rules_before = len(auth_client.get("/api/v1/factories/1/rules/all").json())

    # --- Create data inside factory B ---
    r = auth_client.post(f"/api/v1/factories/{factory_b}/decisions", json={
        "title": "B-only decision", "description": "d", "priority": "p2", "source": "user",
    })
    assert r.status_code == 200
    b_decision_id = r.json()["id"]

    r = auth_client.post(f"/api/v1/factories/{factory_b}/rules", json={
        "name": "B-only rule", "description": "d", "type": "alert", "severity": "high",
        "status": "active", "is_active": True,
        "conditions": [{"field": "level", "operator": "<", "value": 5}],
        "actions": [], "priority": 1,
    })
    assert r.status_code == 200

    r = auth_client.post(f"/api/v1/factories/{factory_b}/rules/execute", json={"level": 1})
    assert r.status_code == 200
    assert any(res["triggered"] for res in r.json()["results"])

    # --- Factory B sees only its own data ---
    b_decisions = auth_client.get(f"/api/v1/factories/{factory_b}/decisions").json()
    assert [d["title"] for d in b_decisions] == ["B-only decision"]
    b_rules = auth_client.get(f"/api/v1/factories/{factory_b}/rules/all").json()
    assert [x["name"] for x in b_rules] == ["B-only rule"]
    b_alerts = auth_client.get(f"/api/v1/factories/{factory_b}/alerts").json()
    assert len(b_alerts) == 1

    # --- Factory "1" did not gain B's data ---
    assert len(auth_client.get("/api/v1/factories/1/decisions").json()) == decisions_before
    assert len(auth_client.get("/api/v1/factories/1/rules/all").json()) == rules_before
    factory1_alerts = auth_client.get("/api/v1/factories/1/alerts").json()
    assert all(a["title"] != "Alert: B-only rule" for a in factory1_alerts)

    # --- Cross-factory object access is a 404 ---
    r = auth_client.get(f"/api/v1/factories/1/decisions/{b_decision_id}")
    assert r.status_code == 404

    # --- Factory B has its own operational model row ---
    r = auth_client.get(f"/api/v1/factories/{factory_b}/operational-model")
    assert r.status_code == 200
    assert r.json()["factory_id"] == factory_b
