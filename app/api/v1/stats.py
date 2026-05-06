import csv
import io
import json
from datetime import datetime, date, timedelta
from pathlib import Path
from fastapi import APIRouter, Query
from fastapi.responses import Response, JSONResponse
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


@router.get("/export")
def export_stats(
    start: str,
    end: str,
    format: str = "csv",
):
    """Export detection stats for a date range as CSV or JSON."""
    try:
        start_date = datetime.strptime(start, "%Y-%m-%d").date()
        end_date = datetime.strptime(end, "%Y-%m-%d").date()
    except ValueError:
        return JSONResponse(status_code=400, content={"detail": "日期格式错误，使用 YYYY-MM-DD"})

    if start_date > end_date:
        return JSONResponse(status_code=400, content={"detail": "开始日期不能晚于结束日期"})

    # Collect records from daily log files
    all_records = []
    current = start_date
    while current <= end_date:
        log_file = settings.LOG_DIR / f"{current.isoformat()}.json"
        if log_file.exists():
            with open(log_file, "r", encoding="utf-8") as f:
                day_records = json.load(f)
                for r in day_records:
                    date_str = current.isoformat()
                    ts = r.get("timestamp", "")
                    # Snapshot format: {"timestamp": "...", "counts": {"class": count}}
                    if "counts" in r and isinstance(r["counts"], dict):
                        for cls, cnt in r["counts"].items():
                            all_records.append({
                                "date": date_str,
                                "timestamp": ts,
                                "class": cls,
                                "count": cnt,
                            })
                    else:
                        # Individual record format: {"timestamp": "...", "class": "...", "count": N}
                        all_records.append({
                            "date": date_str,
                            "timestamp": ts,
                            "class": r.get("class", "unknown"),
                            "count": r.get("count", 0),
                        })
        current += timedelta(days=1)

    if format == "json":
        return JSONResponse(content=all_records)

    # CSV format
    output = io.StringIO()
    writer = csv.writer(output)
    # UTF-8 BOM for Excel (handled by utf-8-sig encoding below)
    writer.writerow(["日期", "时间", "类别", "数量"])
    for r in all_records:
        writer.writerow([r.get("date", ""), r.get("timestamp", ""), r.get("class", ""), r.get("count", 0)])

    return Response(
        content=output.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename=detection_stats_{start}_{end}.csv"},
    )
