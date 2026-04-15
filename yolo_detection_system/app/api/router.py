from fastapi import APIRouter
from app.api.v1 import detection, stream, stats

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(detection.router)
api_router.include_router(stream.router)
api_router.include_router(stats.router)
