import os
import tempfile

# --- Test database ---------------------------------------------------------
# Force an isolated, file-backed SQLite database for the whole test session.
# Environment variables take precedence over the local .env file, so this
# also makes the suite deterministic on machines where .env points at
# PostgreSQL. Must run before any `src.*` import (settings load at import).
_TEST_DB_PATH = os.path.join(tempfile.mkdtemp(prefix="ai_eos_test_"), "test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH}"
os.environ.setdefault("AI_MOCK_MODE", "true")
os.environ.setdefault("DISABLE_TELEMETRY", "true")

import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.core.event_bus import event_bus
from src.domain.models.audit import audit_repository, versioning_service
from src.api.auth import _users, default_user
import json
import time


# ==== Test Client ====
@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


# ==== Test Token ====
@pytest.fixture
def test_token(client):
    """Get a test token for authenticated requests."""
    response = client.post("/api/v1/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


# ==== Authenticated Client ====
@pytest.fixture
def auth_client(client, test_token):
    """Create an authenticated test client."""
    client.headers.update({
        "Authorization": f"Bearer {test_token}"
    })
    return client


# ==== Reset State ====
@pytest.fixture
def reset_state():
    """Reset all state before each test."""
    # Reset event bus
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    
    # Reset audit
    audit_repository._logs = []
    
    # Reset versioning
    versioning_service._versions = {}
    
    yield
    
    # Cleanup after test
    event_bus._handlers = {}
    event_bus._outbox = []
    event_bus._inbox = []
    audit_repository._logs = []
    versioning_service._versions = {}


# ==== Mock Data ====
@pytest.fixture
def mock_factory():
    """Mock factory data."""
    return {
        "id": "1",
        "name": "Test Factory",
        "code": "TF-001",
        "description": "Factory for testing",
        "status": {
            "overall_health": "Healthy",
            "sales_status": "On Target",
            "production_status": "Running",
            "inventory_status": "Adequate",
            "purchasing_status": "On Track",
            "maintenance_status": "Scheduled"
        },
        "data_quality_score": 95.0
    }


@pytest.fixture
def mock_decision():
    """Mock decision data."""
    return {
        "title": "Test Decision",
        "description": "Decision for integration testing",
        "priority": "p2",
        "source": "user",
        "confidence_score": 85.0
    }


@pytest.fixture
def mock_rule():
    """Mock rule data."""
    return {
        "name": "Test Rule",
        "description": "Rule for testing",
        "type": "alert",
        "severity": "high",
        "status": "active",
        "conditions": [
            {"field": "inventory_level", "operator": "<", "value": 1000, "unit": "units"}
        ],
        "actions": [
            {"type": "create_task", "parameters": {"description": "Test task", "priority": "high"}}
        ],
        "is_active": True,
        "priority": 1
    }


@pytest.fixture
def mock_inventory():
    """Mock inventory data."""
    return {
        "name": "Test Product",
        "quantity": 1000,
        "reorderLevel": 500,
        "value": 20000,
        "status": "In Stock"
    }