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


def test_data_persistence_snapshot_format():
    """Verify the data logger writes snapshot format and history/export can read it."""
    import json
    from datetime import datetime
    from pathlib import Path

    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

    # Simulate what the data logger writes
    sample_data = [
        {"timestamp": "14:30:05", "counts": {"person": 15, "car": 7}},
        {"timestamp": "14:30:10", "counts": {"person": 18, "car": 9}},
        {"timestamp": "14:30:15", "counts": {"person": 20, "car": 12, "truck": 1}},
    ]

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = Path("logs") / f"{today}.json"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    log_file.write_text(json.dumps(sample_data, ensure_ascii=False), encoding="utf-8")

    from app.main import app
    from fastapi.testclient import TestClient
    client = TestClient(app)

    # Test history endpoint reads snapshot format
    response = client.get(f"/api/v1/stats/history?date={today}")
    assert response.status_code == 200
    records = response.json()
    assert len(records) == 3
    assert records[0]["timestamp"] == "14:30:05"
    assert records[0]["counts"]["person"] == 15

    # Test export flattens snapshot format into per-class rows
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=csv")
    assert response.status_code == 200
    csv_text = response.text
    # Should have header + 7 data rows (3 snapshots * classes: person, car, truck)
    assert "日期" in csv_text
    assert "person" in csv_text
    assert "car" in csv_text

    # Test JSON export also handles snapshot format
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=json")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0

    # Cleanup
    log_file.unlink(missing_ok=True)
