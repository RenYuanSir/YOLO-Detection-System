from typing import Dict, Optional, Any
import numpy as np
from ultralytics import solutions


class ObjectCounter:
    """Ultralytics solutions.ObjectCounter wrapper, adapted for the existing architecture.

    Encapsulates the official real-time region-crossing counting and trajectory
    drawing capabilities, exposing update / get_summary / reset interfaces
    compatible with the old custom counter.
    """

    def __init__(
        self,
        model_path: str,
        region: Optional[list[tuple[int, int]]] = None,
        device: str = "cpu",
        half: bool = False,
        imgsz: tuple[int, int] = (640, 640),
    ):
        self._model_path = model_path
        self._region = region
        self._device = device
        self._half = half
        self._imgsz = imgsz
        self._counter: Optional[solutions.ObjectCounter] = None

    def _ensure_initialized(self, frame: np.ndarray) -> None:
        """Lazy init: create the official ObjectCounter based on first frame size."""
        if self._counter is not None:
            return

        h, w = frame.shape[:2]
        # Default to vertical line at frame center for horizontal camera movement
        reg_pts = self._region if self._region else [(w // 2, 0), (w // 2, h)]

        self._counter = solutions.ObjectCounter(
            model=self._model_path,
            region=reg_pts,
            device=self._device,
            half=self._half,
            imgsz=self._imgsz,
            show_in=True,
            show_out=True,
        )

    def update(self, frame: np.ndarray) -> tuple[np.ndarray, Optional[Dict[str, int]]]:
        """Run detection, tracking, counting and visualization on a single frame.

        Args:
            frame: Raw BGR frame.

        Returns:
            (annotated_frame, counts)
            annotated_frame: Frame with bounding boxes, track lines, counting line/text.
            counts: Cumulative total counts per class (IN + OUT) for this frame.
        """
        self._ensure_initialized(frame)
        annotated = self._counter.count(im0=frame)

        counts: Dict[str, int] = {}
        if hasattr(self._counter, "classwise_counts") and self._counter.classwise_counts:
            for key, val in self._counter.classwise_counts.items():
                in_c = val.get("IN", 0) if isinstance(val, dict) else getattr(val, "IN", 0)
                out_c = val.get("OUT", 0) if isinstance(val, dict) else getattr(val, "OUT", 0)
                if (in_c + out_c) > 0:
                    counts[key] = in_c + out_c

        return annotated, counts

    def get_summary(self) -> Dict[str, int]:
        """Return cumulative total counts for all classes (IN + OUT)."""
        summary: Dict[str, int] = {}
        if not (self._counter and hasattr(self._counter, "classwise_counts")):
            return summary

        for key, val in self._counter.classwise_counts.items():
            in_c = val.get("IN", 0) if isinstance(val, dict) else getattr(val, "IN", 0)
            out_c = val.get("OUT", 0) if isinstance(val, dict) else getattr(val, "OUT", 0)
            summary[key] = in_c + out_c

        return summary

    def reset(self) -> None:
        """Reset counter state."""
        if self._counter is None:
            return
        if hasattr(self._counter, "reset"):
            self._counter.reset()
        else:
            self._counter.in_count = 0
            self._counter.out_count = 0
            self._counter.counted_ids = []
            self._counter.classwise_counts = {}
            if hasattr(self._counter, "track_history"):
                self._counter.track_history.clear()
