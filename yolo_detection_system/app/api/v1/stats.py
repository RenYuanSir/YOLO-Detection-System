import json
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, Query
from app.schemas.detection import CurrentStats
from app.services.stream_manager import StreamManager
from app.config import settings

router = APIRouter(prefix="/stats", tags=["stats"])
manager = StreamManager()


@router.get("/current", response_model=CurrentStats)
def get_current_stats():
    current_counts = manager.get_current_counts()
    total_counts = manager.get_total_counts()
    return CurrentStats(
        current_counts=current_counts,
        current_total=sum(current_counts.values()),
        total_counts=total_counts,
        total_total=sum(total_counts.values()),
    )


@router.get("/history")
def get_history(date: str = Query(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))):
    log_file = settings.LOG_DIR / f"{date}.json"
    if not log_file.exists():
        return []
    with open(log_file, "r", encoding="utf-8") as f:
        return json.load(f)
