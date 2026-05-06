from pathlib import Path
from typing import Optional
import cv2
import numpy as np


class VideoProcessor:
    def __init__(self):
        self._cap: cv2.VideoCapture | None = None
        self.file_path: str = ""
        self.fps: float = 0.0

    def open(self, file_path: str) -> float:
        self.close()
        self.file_path = file_path
        self._cap = cv2.VideoCapture(file_path)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open video file: {file_path}")
        self.fps = self._cap.get(cv2.CAP_PROP_FPS) or 30.0
        return self.fps

    def read_frame(self) -> Optional[np.ndarray]:
        if not self.is_open():
            return None
        ret, frame = self._cap.read()
        if not ret:
            return None
        return frame

    def reset(self) -> None:
        if self.is_open():
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    def close(self) -> None:
        if self._cap:
            self._cap.release()
        self._cap = None
        self.file_path = ""
        self.fps = 0.0
