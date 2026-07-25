from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "ai-eos-template-service"


def test_hello_world():
    response = client.get("/api/v1/hello")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Hello from AI-EOS Template Service!"
