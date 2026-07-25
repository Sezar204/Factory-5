import pytest

pytestmark = pytest.mark.integration


def test_ai_recommendation(auth_client):
    """Test generating AI recommendation."""
    payload = {
        "context": {},
        "temperature": 0.7,
        "max_tokens": 1024
    }
    response = auth_client.post("/api/v1/factories/1/ai/recommend", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "recommendation" in data
    assert "confidence" in data
    assert "evidence" in data


def test_ai_memory_set(auth_client):
    """Test setting AI memory."""
    response = auth_client.post(
        "/api/v1/factories/1/ai/memory?key=test_key&value=test_value",
        json={}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Memory set"
    assert "id" in data


def test_ai_memory_get(auth_client):
    """Test getting AI memory."""
    response = auth_client.get("/api/v1/factories/1/ai/memory")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1