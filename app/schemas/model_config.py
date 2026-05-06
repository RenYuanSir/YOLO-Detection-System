from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field


class ModelConfig(BaseModel):
    model_path: str = "models/best.pt"
    inference_size: int = Field(default=640, ge=320, le=1280)
    cuda_device: str = "cuda:0"
    use_fp16: bool = True
    use_tensorrt: bool = False
    confidence_threshold: float = Field(default=0.5, ge=0.1, le=0.9)
    counting_region: Optional[List[List[int]]] = None


class ModelConfigResponse(BaseModel):
    config: ModelConfig
    needs_restart_fields: list[str] = ["model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"]
    hot_reload_fields: list[str] = ["confidence_threshold", "counting_region"]


class ModelConfigUpdate(BaseModel):
    model_path: Optional[str] = None
    inference_size: Optional[int] = None
    cuda_device: Optional[str] = None
    use_fp16: Optional[bool] = None
    use_tensorrt: Optional[bool] = None
    confidence_threshold: Optional[float] = None
    counting_region: Optional[List[List[int]]] = None
