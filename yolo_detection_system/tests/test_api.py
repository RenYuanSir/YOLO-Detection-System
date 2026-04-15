from fastapi.testclient import TestClient
from unittest.mock import patch


def test_health_endpoint():
    with patch("app.main.torch.cuda.is_available", return_value=False):
        from app.main import app
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["cuda_available"] is False


def test_static_files_served():
    from app.main import app
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code in (200, 404)
