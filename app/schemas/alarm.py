from pydantic import BaseModel, Field


class AlarmConfig(BaseModel):
    enabled: bool = True
    cpu_threshold: int = Field(default=80, ge=50, le=100)
    memory_threshold: int = Field(default=85, ge=50, le=100)
    fps_min_threshold: int = Field(default=5, ge=1, le=30)
    cooldown_seconds: int = Field(default=30, ge=10, le=300)
