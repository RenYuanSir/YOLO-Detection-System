from app.config import settings


def test_settings_model_path_exists():
    assert settings.MODELS_DIR.exists() is True


def test_settings_log_dir_exists():
    assert settings.LOG_DIR.exists() is True


def test_settings_cuda_device():
    assert settings.CUDA_DEVICE in ("cuda:0", "cpu")
