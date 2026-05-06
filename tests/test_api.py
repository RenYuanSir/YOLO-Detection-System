import os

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


def test_get_alarm_config():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    response = client.get("/api/v1/system/alarm/config")
    assert response.status_code == 200
    data = response.json()
    assert "enabled" in data
    assert "cpu_threshold" in data


def test_update_alarm_config():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    payload = {"enabled": True, "cpu_threshold": 90, "memory_threshold": 80, "fps_min_threshold": 10, "cooldown_seconds": 60}
    response = client.post("/api/v1/system/alarm/config", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["cpu_threshold"] == 90
    assert data["cooldown_seconds"] == 60


def test_alarm_config_validation():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    payload = {"enabled": True, "cpu_threshold": 200, "memory_threshold": 80, "fps_min_threshold": 10, "cooldown_seconds": 60}
    response = client.post("/api/v1/system/alarm/config", json=payload)
    assert response.status_code == 422


def test_get_model_config():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    response = client.get("/api/v1/system/model/config")
    assert response.status_code == 200
    data = response.json()
    assert "config" in data
    assert "needs_restart_fields" in data
    assert "hot_reload_fields" in data


def test_update_model_config():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    payload = {"confidence_threshold": 0.75}
    response = client.put("/api/v1/system/model/config", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["config"]["confidence_threshold"] == 0.75


def test_export_stats_csv():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers.get("content-type", "")


def test_export_stats_json():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=json")
    assert response.status_code == 200


def test_export_invalid_date():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    response = client.get("/api/v1/stats/export?start=bad&end=2024-01-01")
    assert response.status_code == 400


def test_export_date_range_invalid():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)
    response = client.get("/api/v1/stats/export?start=2024-12-31&end=2024-01-01")
    assert response.status_code == 400
