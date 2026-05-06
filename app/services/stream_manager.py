import json
import threading
import queue
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Iterator
import numpy as np
import cv2

from app.core.pipeline import CaptureThread, InferenceThread
from app.config import settings
from app.utils.logger import logger


class StreamManager:
    _instance: Optional["StreamManager"] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "StreamManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self._state_lock = threading.RLock()
        self.running = False
        self.source: Optional[str] = None
        self.fps = 0.0
        self.device_name: Optional[str] = None
        self.usb_speed: Optional[str] = None
        self.current_counts: dict = {}
        self.error_message: Optional[str] = None
        self.inference_time: Optional[float] = None
        self.last_activity = time.time()

        self._raw_queue: queue.Queue = queue.Queue(maxsize=2)
        self._result_queue: queue.Queue = queue.Queue(maxsize=1)
        self._stop_event = threading.Event()
        self._capture_thread: Optional[CaptureThread] = None
        self._inference_thread: Optional[InferenceThread] = None

        # Data persistence: buffered snapshots written to daily JSON
        self._data_buffer: list[dict] = []
        self._data_lock = threading.Lock()
        self._last_flush = time.time()
        self._flush_interval = 5  # seconds

    def start(self, source: str) -> None:
        with self._state_lock:
            if self.running:
                raise RuntimeError("Stream already running")

            self.stop()
            self._stop_event.clear()
            self._raw_queue = queue.Queue(maxsize=2)
            self._result_queue = queue.Queue(maxsize=1)

            self.source = source
            self.error_message = None
            self.current_counts = {}
            self.fps = 0.0
            self.inference_time = None
            self.device_name = None
            self.usb_speed = None
            self.last_activity = time.time()

            self._capture_thread = CaptureThread(
                source=source,
                raw_queue=self._raw_queue,
                stop_event=self._stop_event,
                on_error=self._on_error,
                on_finished=self._on_finished,
            )
            self._inference_thread = InferenceThread(
                raw_queue=self._raw_queue,
                result_queue=self._result_queue,
                stop_event=self._stop_event,
                model_path=str(settings.MODEL_PATH),
                region=settings.COUNTING_REGION,
                device=settings.CUDA_DEVICE,
                half=settings.USE_FP16,
                imgsz=settings.INFERENCE_SIZE,
                on_counts=self._on_counts,
                on_fps=self._on_fps,
                on_inference_time=self._on_inference_time,
            )

            self._capture_thread.start()
            self._inference_thread.start()
            self.running = True

            if source.lower() == "depthai":
                deadline = time.time() + 3.0
                while time.time() < deadline:
                    if self._capture_thread.camera.is_connected():
                        self.device_name = self._capture_thread.camera.device_name
                        self.usb_speed = self._capture_thread.camera.usb_speed
                        break
                    time.sleep(0.1)

            logger.info(f"Stream started from source: {source}")

    def stop(self) -> None:
        with self._state_lock:
            if not self.running and not self._capture_thread and not self._inference_thread:
                return

            logger.info("Stopping stream...")
            self._stop_event.set()

            if self._capture_thread:
                self._capture_thread.join(timeout=2.0)
            if self._inference_thread:
                self._inference_thread.join(timeout=2.0)

            self._capture_thread = None
            self._inference_thread = None
            self.running = False
            self.source = None
            self.fps = 0.0
            self.inference_time = None
            self.error_message = None

            # Flush remaining buffered data
            with self._data_lock:
                self._flush_locked()

            logger.info("Stream stopped")

    def reset_counter(self) -> None:
        with self._state_lock:
            if self._inference_thread:
                self._inference_thread.reset_counter()
            self.current_counts = {}
            logger.info("Counter reset")

    def get_frame_generator(self) -> Iterator[bytes]:
        """Yield MJPEG frame bytes."""
        with self._state_lock:
            result_queue = self._result_queue
            running = self.running

        while running:
            try:
                frame: np.ndarray = result_queue.get(timeout=1.0)
            except queue.Empty:
                with self._state_lock:
                    result_queue = self._result_queue
                    running = self.running
                    if self._capture_thread and not self._capture_thread.is_alive():
                        running = False
                continue

            ret, jpeg = cv2.imencode(".jpg", frame)
            if not ret:
                continue

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + jpeg.tobytes()
                + b"\r\n"
            )

    def _on_counts(self, counts: dict) -> None:
        with self._state_lock:
            self.current_counts = counts
            self.last_activity = time.time()
        self._buffer_snapshot(counts)

    def _buffer_snapshot(self, counts: dict) -> None:
        """Buffer a timestamped snapshot and flush to disk periodically."""
        now = time.time()
        with self._data_lock:
            self._data_buffer.append({
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "counts": dict(counts),
            })
            if now - self._last_flush >= self._flush_interval:
                self._flush_locked()

    def _flush_locked(self) -> None:
        """Write buffered snapshots to the daily JSON file. Caller must hold _data_lock."""
        if not self._data_buffer:
            return

        today = datetime.now().strftime("%Y-%m-%d")
        log_path = settings.LOG_DIR / f"{today}.json"

        existing: list = []
        if log_path.exists():
            try:
                existing = json.loads(log_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass

        existing.extend(self._data_buffer)
        self._data_buffer.clear()

        settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_path.write_text(json.dumps(existing, ensure_ascii=False), encoding="utf-8")
        self._last_flush = time.time()

    def _on_fps(self, fps: float) -> None:
        with self._state_lock:
            self.fps = fps
            self.last_activity = time.time()

    def _on_inference_time(self, inference_time: float) -> None:
        with self._state_lock:
            self.inference_time = round(inference_time, 1)
            self.last_activity = time.time()

    def _on_error(self, message: str) -> None:
        with self._state_lock:
            self.error_message = message
            self.running = False
        logger.error(message)
        self._stop_event.set()

    def _on_finished(self) -> None:
        """Called when capture thread finishes naturally (e.g., video EOF)."""
        with self._state_lock:
            self.running = False
        logger.info("Stream finished")
        self._stop_event.set()

    def get_status(self) -> dict:
        with self._state_lock:
            return {
                "running": self.running,
                "source": self.source,
                "fps": round(self.fps, 1),
                "device_name": self.device_name,
                "usb_speed": self.usb_speed,
                "error_message": self.error_message,
                "inference_time": self.inference_time,
            }

    def get_current_counts(self) -> dict:
        with self._state_lock:
            return dict(self.current_counts)

    def get_total_counts(self) -> dict:
        with self._state_lock:
            if self._inference_thread:
                return self._inference_thread.counter.get_summary()
            return {}
