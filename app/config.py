from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    BASE_DIR: Path = Path(__file__).parent
    ASSETS_DIR: Path = BASE_DIR / "assets"
    ICONS_DIR: Path = ASSETS_DIR / "icons"
    MODELS_DIR: Path = BASE_DIR.parent / "models"
    WEB_DIR: Path = BASE_DIR.parent / "web"
    LOG_DIR: Path = BASE_DIR.parent / "logs"

    MODEL_PATH: Path = MODELS_DIR / "best.pt"

    WINDOW_TITLE: str = "DepthAI-YOLO 目标检测系统"
    CAMERA_PREVIEW_SIZE: tuple[int, int] = (640, 480)
    INFERENCE_SIZE: tuple[int, int] = (640, 640)

    CUDA_DEVICE: str = "cuda:0"
    USE_FP16: bool = True
    USE_TENSORRT: bool = False

    LOG_FILE_NAME: str = "app.log"
    LOG_RETENTION_DAYS: int = 7

    # Object counting region: list of (x, y) points.
    # None defaults to a horizontal line at frame center.
    COUNTING_REGION: list[tuple[int, int]] | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
