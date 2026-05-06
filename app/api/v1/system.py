import json
from pathlib import Path

import psutil
from fastapi import APIRouter

from app.schemas.alarm import AlarmConfig

router = APIRouter(prefix="/system", tags=["system"])

ALARM_CONFIG_PATH = Path("logs/alarm_config.json")


def _load_alarm_config() -> AlarmConfig:
    if ALARM_CONFIG_PATH.exists():
        with open(ALARM_CONFIG_PATH, "r", encoding="utf-8") as f:
            return AlarmConfig(**json.load(f))
    return AlarmConfig()


def _save_alarm_config(config: AlarmConfig) -> None:
    ALARM_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(ALARM_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config.model_dump(), f, indent=2)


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
