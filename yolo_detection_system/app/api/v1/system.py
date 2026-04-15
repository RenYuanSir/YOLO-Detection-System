import psutil
from fastapi import APIRouter

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/metrics")
def get_system_metrics():
    return {
        "cpu_usage": psutil.cpu_percent(interval=0.1),
        "memory_usage": psutil.virtual_memory().percent,
    }
