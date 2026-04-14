from app.config import Settings


def test_settings_defaults():
    s = Settings()
    assert s.CUDA_DEVICE == "cuda:0"
    assert s.LOG_RETENTION_DAYS == 7
    assert s.INFERENCE_SIZE == (640, 640)
    assert s.MODEL_PATH.name == "best.pt"


def test_settings_env_override(monkeypatch):
    monkeypatch.setenv("CUDA_DEVICE", "cpu")
    monkeypatch.setenv("LOG_RETENTION_DAYS", "14")
    s = Settings()
    assert s.CUDA_DEVICE == "cpu"
    assert s.LOG_RETENTION_DAYS == 14
