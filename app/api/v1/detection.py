from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.schemas.detection import StartRequest, DetectionStatus
from app.services.stream_manager import StreamManager

router = APIRouter(prefix="/detection", tags=["detection"])
manager = StreamManager()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/start")
def start_detection(request: StartRequest):
    try:
        manager.start(request.source)
        return {"message": "Detection started", "source": request.source}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="只支持视频文件")
    try:
        dest = UPLOAD_DIR / file.filename
        with open(dest, "wb") as f:
            while chunk := await file.read(1024 * 1024):
                f.write(chunk)
        return {"filename": file.filename, "path": str(dest)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {e}")


@router.post("/stop")
def stop_detection():
    manager.stop()
    return {"message": "Detection stopped"}


@router.post("/reset")
def reset_counter():
    manager.reset_counter()
    return {"message": "Counter reset"}


@router.get("/status", response_model=DetectionStatus)
def get_status():
    return DetectionStatus(**manager.get_status())
