import sys
from pathlib import Path
from loguru import logger

from app.config import settings

__all__ = ["setup_logging", "logger"]


def setup_logging() -> None:
    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = settings.LOG_DIR / settings.LOG_FILE_NAME

    logger.remove()
    logger.add(
        sys.stdout,
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
    logger.add(
        str(log_path),
        rotation="00:00",
        retention=f"{settings.LOG_RETENTION_DAYS} days",
        level="INFO",
        encoding="utf-8",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
