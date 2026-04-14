from fastapi import APIRouter, Response
from fastapi.responses import StreamingResponse
from app.services.stream_manager import StreamManager

router = APIRouter(prefix="/stream", tags=["stream"])
manager = StreamManager()


@router.get("/video_feed")
def video_feed():
    if not manager.running:
        return Response(content="Stream not running", status_code=503)
    return StreamingResponse(
        manager.get_frame_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
