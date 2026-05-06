import json
from pathlib import Path

import psutil
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas.alarm import AlarmConfig
from app.schemas.model_config import ModelConfig, ModelConfigResponse, ModelConfigUpdate

router = APIRouter(prefix="/system", tags=["system"])

ALARM_CONFIG_PATH = settings.LOG_DIR / "alarm_config.json"


def _load_alarm_config() -> AlarmConfig:
    try:
        if ALARM_CONFIG_PATH.exists():
            with open(ALARM_CONFIG_PATH, "r", encoding="utf-8") as f:
                return AlarmConfig(**json.load(f))
        return AlarmConfig()
    except (json.JSONDecodeError, OSError) as e:
        raise HTTPException(status_code=500, detail=f"Failed to load alarm config: {e}")


def _save_alarm_config(config: AlarmConfig) -> None:
    try:
        ALARM_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(ALARM_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config.model_dump(), f, indent=2)
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"Failed to save alarm config: {e}")


@router.get("/metrics")
def get_system_metrics():
    return {
        "cpu_usage": psutil.cpu_percent(interval=0.1),
        "memory_usage": psutil.virtual_memory().percent,
    }


@router.get("/alarm/config", response_model=AlarmConfig)
def get_alarm_config():
    return _load_alarm_config()


@router.post("/alarm/config", response_model=AlarmConfig)
def update_alarm_config(config: AlarmConfig):
    _save_alarm_config(config)
    return config


MODEL_CONFIG_PATH = settings.LOG_DIR / "model_config.json"


def _load_model_config() -> ModelConfig:
    """Load from JSON file, falling back to pydantic-settings defaults for missing keys."""
    file_data = {}
    if MODEL_CONFIG_PATH.exists():
        try:
            with open(MODEL_CONFIG_PATH, "r", encoding="utf-8") as f:
                file_data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            raise HTTPException(status_code=500, detail=f"Failed to load model config: {e}")
    defaults = {
        "model_path": str(settings.MODEL_PATH),
        "inference_size": settings.INFERENCE_SIZE[0],
        "cuda_device": settings.CUDA_DEVICE,
        "use_fp16": settings.USE_FP16,
        "use_tensorrt": settings.USE_TENSORRT,
        "confidence_threshold": 0.5,
        "counting_region": settings.COUNTING_REGION,
    }
    merged = {**defaults, **{k: v for k, v in file_data.items() if v is not None}}
    return ModelConfig(**merged)


def _save_model_config(config_data: dict) -> None:
    MODEL_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(MODEL_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=2)
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"Failed to save model config: {e}")


@router.get("/model/config", response_model=ModelConfigResponse)
def get_model_config():
    config = _load_model_config()
    return ModelConfigResponse(
        config=config,
        needs_restart_fields=["model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"],
        hot_reload_fields=["confidence_threshold", "counting_region"],
    )


@router.put("/model/config", response_model=ModelConfigResponse)
def update_model_config(update: ModelConfigUpdate):
    current = _load_model_config()
    update_data = update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if hasattr(current, field) and value is not None:
            setattr(current, field, value)

    restart_fields = {"model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"}

    _save_model_config(current.model_dump())

    return ModelConfigResponse(
        config=current,
        needs_restart_fields=list(restart_fields),
        hot_reload_fields=["confidence_threshold", "counting_region"],
    )
