import os
from pathlib import Path


class Config:
    # 路径配置
    BASE_DIR = Path(__file__).parent
    ASSETS_DIR = BASE_DIR / "assets"
    ICONS_DIR = ASSETS_DIR / "icons"
    MODELS_DIR = ASSETS_DIR / "models"

    # 模型配置
    MODEL_PATH = str(MODELS_DIR / "best.pt")

    # 界面配置
    WINDOW_TITLE = "DepthAI-YOLO 目标检测系统"
    WINDOW_SIZE = (1280, 720)

    # 摄像头配置
    CAMERA_PREVIEW_SIZE = (520, 400)

    # 日志配置
    LOG_FILE = "detection.log"
    # 数据文件配置
    LOG_DIR = "detection_logs"
    LOG_FORMAT = {
        "timestamp": "",
        "counts": {
            "class_name": {
                "IN": 0,
                "OUT": 0
            }
        }
    }

    @classmethod
    def setup_directories(cls):
        """确保所需目录存在"""
        os.makedirs(cls.ICONS_DIR, exist_ok=True)
        os.makedirs(cls.MODELS_DIR, exist_ok=True)


Config.setup_directories()
