from fastapi import APIRouter, HTTPException
from app.schemas.detection import StartRequest, DetectionStatus
from app.services.stream_manager import StreamManager

router = APIRouter(prefix="/detection", tags=["detection"])
manager = StreamManager()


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
