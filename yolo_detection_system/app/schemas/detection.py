from pydantic import BaseModel
from typing import Dict, Optional


class StartRequest(BaseModel):
    source: str


class DetectionStatus(BaseModel):
    running: bool
    source: Optional[str] = None
    fps: float
    device_name: Optional[str] = None
    usb_speed: Optional[str] = None
    error_message: Optional[str] = None
    inference_time: Optional[float] = None


class CurrentStats(BaseModel):
    current_counts: Dict[str, int]
    current_total: int
    total_counts: Dict[str, int]
    total_total: int


class HealthCheck(BaseModel):
    status: str
    cuda_available: bool
    model_loaded: bool
