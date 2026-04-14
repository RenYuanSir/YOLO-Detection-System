import numpy as np
from pathlib import Path

from app.config import settings
from app.utils.logger import logger


class ObjectDetector:
    def __init__(self, model_path: str | Path | None = None):
        import torch
        import ultralytics

        self.YOLO = ultralytics.YOLO
        self.model_path = Path(model_path or settings.MODEL_PATH)
        self.device = settings.CUDA_DEVICE if torch.cuda.is_available() else "cpu"
        self.half = settings.USE_FP16 and self.device != "cpu"
        self._load_model()

    def _load_model(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")

        logger.info(f"Loading YOLO model from {self.model_path} on {self.device}")
        self.model = self.YOLO(str(self.model_path))

        if settings.USE_TENSORRT:
            engine_path = self.model_path.with_suffix(".engine")
            if not engine_path.exists():
                logger.info("Exporting TensorRT engine...")
                self.model.export(format="engine", half=self.half)
            self.model = self.YOLO(str(engine_path))

        if not hasattr(self.model, "names"):
            raise ValueError("Loaded model does not contain class names")

        self.class_names = self.model.names
        logger.info(f"Model loaded. Classes: {self.class_names}")

    def detect(self, frame: np.ndarray):
        """Run tracking inference on a single frame."""
        results = self.model.track(
            frame,
            persist=True,
            verbose=False,
            device=self.device,
            half=self.half,
            imgsz=settings.INFERENCE_SIZE[0],
        )
        return results[0] if results else None
