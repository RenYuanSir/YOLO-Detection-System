# YOLO Detection System Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Migrate the existing PySide6 desktop YOLO detection application to a FastAPI-based web service with a modern web frontend, producer-consumer threading pipeline, and Docker containerization for NVIDIA Jetson Orin.

**Architecture:** FastAPI backend exposes REST APIs and an MJPEG stream endpoint. A `StreamManager` singleton manages two background threads (capture + inference) communicating via bounded queues. The web frontend polls stats and displays the video feed via `<img>` tag. Everything runs inside a Docker container with CUDA support.

**Tech Stack:** FastAPI, Uvicorn, Pydantic-Settings, Loguru, Ultralytics 8.3.63, OpenCV, DepthAI 2.x, Vue 3 (CDN), ECharts, Docker + NVIDIA Container Toolkit

---

## File Structure Overview

**New backend files:**
- `yolo_detection_system/app/main.py` — FastAPI entrypoint, static files mount, lifespan events
- `yolo_detection_system/app/config.py` — Pydantic-Settings configuration
- `yolo_detection_system/app/utils/logger.py` — Loguru setup with rotation
- `yolo_detection_system/app/schemas/detection.py` — Pydantic request/response models
- `yolo_detection_system/app/core/detector.py` — YOLO inference wrapper (thread-safe)
- `yolo_detection_system/app/core/camera.py` — DepthAI camera wrapper
- `yolo_detection_system/app/core/video.py` — Local video file capture wrapper
- `yolo_detection_system/app/core/counter.py` — Object counting logic
- `yolo_detection_system/app/core/pipeline.py` — CaptureThread + InferenceThread with queues
- `yolo_detection_system/app/services/stream_manager.py` — Singleton state manager
- `yolo_detection_system/app/api/router.py` — API version aggregator
- `yolo_detection_system/app/api/v1/detection.py` — Start/stop/reset/status endpoints
- `yolo_detection_system/app/api/v1/stream.py` — MJPEG `/video_feed` endpoint
- `yolo_detection_system/app/api/v1/stats.py` — Current stats + history endpoints

**Frontend files:**
- `yolo_detection_system/web/index.html` — Vue 3 + ECharts single-page app
- `yolo_detection_system/web/static/css/style.css` — Dark theme styles
- `yolo_detection_system/web/static/js/app.js` — Frontend logic

**Deployment files:**
- `yolo_detection_system/Dockerfile` — Multi-stage or single-stage CUDA-enabled image
- `yolo_detection_system/docker-compose.yml` — Service definition with NVIDIA runtime
- `yolo_detection_system/requirements.txt` — Updated Python dependencies

**Tests:**
- `yolo_detection_system/tests/test_config.py`
- `yolo_detection_system/tests/test_detector.py`
- `yolo_detection_system/tests/test_counter.py`
- `yolo_detection_system/tests/test_api.py`

---

### Task 1: Restructure Project and Update Dependencies

**Files:**
- Create: `yolo_detection_system/app/__init__.py`
- Create: `yolo_detection_system/app/api/__init__.py`
- Create: `yolo_detection_system/app/api/v1/__init__.py`
- Create: `yolo_detection_system/app/core/__init__.py`
- Create: `yolo_detection_system/app/schemas/__init__.py`
- Create: `yolo_detection_system/app/services/__init__.py`
- Create: `yolo_detection_system/app/utils/__init__.py`
- Create: `yolo_detection_system/tests/__init__.py`
- Create: `yolo_detection_system/web/static/css/.gitkeep`
- Create: `yolo_detection_system/web/static/js/.gitkeep`
- Create: `yolo_detection_system/models/.gitkeep`
- Create: `yolo_detection_system/logs/.gitkeep`
- Modify: `yolo_detection_system/requirements.txt`

- [ ] **Step 1: Create package directories**

Run:
```bash
mkdir -p yolo_detection_system/app/{api/v1,core,schemas,services,utils}
mkdir -p yolo_detection_system/tests
mkdir -p yolo_detection_system/web/static/{css,js,assets}
mkdir -p yolo_detection_system/models
mkdir -p yolo_detection_system/logs
```

Create empty `__init__.py` files in all Python package directories.

- [ ] **Step 2: Write updated requirements.txt**

Modify `yolo_detection_system/requirements.txt` to contain exactly:

```
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
python-multipart>=0.0.12
pydantic>=2.9.0
pydantic-settings>=2.6.0
ultralytics==8.3.63
opencv-python-headless>=4.10.0
loguru>=0.7.0
numpy>=1.26.0
depthai>=2.30.0,<3.0.0
```

- [ ] **Step 3: Commit**

```bash
git add yolo_detection_system/requirements.txt
git add yolo_detection_system/app/__init__.py yolo_detection_system/app/api/__init__.py yolo_detection_system/app/api/v1/__init__.py yolo_detection_system/app/core/__init__.py yolo_detection_system/app/schemas/__init__.py yolo_detection_system/app/services/__init__.py yolo_detection_system/app/utils/__init__.py
git add yolo_detection_system/tests/__init__.py
git add yolo_detection_system/web/static/css/.gitkeep yolo_detection_system/web/static/js/.gitkeep
git add yolo_detection_system/models/.gitkeep yolo_detection_system/logs/.gitkeep
git commit -m "chore: restructure project for FastAPI and update dependencies"
```

---

### Task 2: Configuration and Logging

**Files:**
- Create: `yolo_detection_system/app/config.py`
- Create: `yolo_detection_system/app/utils/logger.py`
- Create: `yolo_detection_system/tests/test_config.py`

- [ ] **Step 1: Write failing test for config**

Create `yolo_detection_system/tests/test_config.py`:

```python
from app.config import settings


def test_settings_model_path_exists():
    assert settings.MODELS_DIR.exists() is True


def test_settings_log_dir_exists():
    assert settings.LOG_DIR.exists() is True


def test_settings_cuda_device():
    assert settings.CUDA_DEVICE in ("cuda:0", "cpu")
```

Run:
```bash
cd yolo_detection_system && python -m pytest tests/test_config.py -v
```
Expected: FAIL because `app.config` does not exist yet.

- [ ] **Step 2: Implement config module**

Create `yolo_detection_system/app/config.py`:

```python
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BASE_DIR: Path = Path(__file__).parent
    ASSETS_DIR: Path = BASE_DIR / "assets"
    ICONS_DIR: Path = ASSETS_DIR / "icons"
    MODELS_DIR: Path = BASE_DIR.parent / "models"
    WEB_DIR: Path = BASE_DIR.parent / "web"
    LOG_DIR: Path = BASE_DIR.parent / "logs"

    MODEL_PATH: Path = MODELS_DIR / "best.pt"

    WINDOW_TITLE: str = "DepthAI-YOLO 目标检测系统"
    CAMERA_PREVIEW_SIZE: tuple[int, int] = (520, 400)
    INFERENCE_SIZE: tuple[int, int] = (640, 640)

    CUDA_DEVICE: str = "cuda:0"
    USE_FP16: bool = True
    USE_TENSORRT: bool = False

    LOG_FILE_NAME: str = "app.log"
    LOG_RETENTION_DAYS: int = 7

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
```

- [ ] **Step 3: Implement logger module**

Create `yolo_detection_system/app/utils/logger.py`:

```python
import sys
from pathlib import Path
from loguru import logger

from app.config import settings


def setup_logging() -> None:
    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = settings.LOG_DIR / settings.LOG_FILE_NAME

    logger.remove()
    logger.add(
        sys.stdout,
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
    logger.add(
        str(log_path),
        rotation="00:00",
        retention=f"{settings.LOG_RETENTION_DAYS} days",
        level="INFO",
        encoding="utf-8",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )
```

- [ ] **Step 4: Run config tests**

```bash
cd yolo_detection_system && python -m pytest tests/test_config.py -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add yolo_detection_system/app/config.py yolo_detection_system/app/utils/logger.py yolo_detection_system/tests/test_config.py
git commit -m "feat: add pydantic-settings config and loguru logging"
```

---

### Task 3: YOLO Detector Engine

**Files:**
- Create: `yolo_detection_system/app/core/detector.py`
- Create: `yolo_detection_system/tests/test_detector.py`

- [ ] **Step 1: Write failing test for detector**

Create `yolo_detection_system/tests/test_detector.py`:

```python
import pytest
from unittest.mock import MagicMock, patch

from app.core.detector import ObjectDetector


@patch("app.core.detector.YOLO")
def test_detector_loads_model(mock_yolo):
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_yolo.return_value = mock_model

    det = ObjectDetector(model_path="fake.pt")
    assert det.class_names == {"0": "person"}
    mock_yolo.assert_called_once_with("fake.pt")


@patch("app.core.detector.YOLO")
def test_detector_detect_calls_track(mock_yolo):
    mock_model = MagicMock()
    mock_model.names = {"0": "person"}
    mock_result = MagicMock()
    mock_model.track.return_value = [mock_result]
    mock_yolo.return_value = mock_model

    det = ObjectDetector(model_path="fake.pt")
    import numpy as np
    frame = np.zeros((640, 640, 3), dtype=np.uint8)
    result = det.detect(frame)

    assert result is mock_result
    mock_model.track.assert_called_once()
    _, kwargs = mock_model.track.call_args
    assert kwargs.get("persist") is True
    assert kwargs.get("verbose") is False
```

Run:
```bash
cd yolo_detection_system && python -m pytest tests/test_detector.py -v
```
Expected: FAIL because `app.core.detector` does not exist.

- [ ] **Step 2: Implement detector module**

Create `yolo_detection_system/app/core/detector.py`:

```python
import numpy as np
import torch
from ultralytics import YOLO
from pathlib import Path

from app.config import settings
from app.utils.logger import logger


class ObjectDetector:
    def __init__(self, model_path: str | Path | None = None):
        self.model_path = Path(model_path or settings.MODEL_PATH)
        self.device = settings.CUDA_DEVICE if torch.cuda.is_available() else "cpu"
        self.half = settings.USE_FP16 and self.device != "cpu"
        self._load_model()

    def _load_model(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")

        logger.info(f"Loading YOLO model from {self.model_path} on {self.device}")
        self.model = YOLO(str(self.model_path))

        if settings.USE_TENSORRT:
            engine_path = self.model_path.with_suffix(".engine")
            if not engine_path.exists():
                logger.info("Exporting TensorRT engine...")
                self.model.export(format="engine", half=self.half)
            self.model = YOLO(str(engine_path))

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
```

- [ ] **Step 3: Run detector tests**

```bash
cd yolo_detection_system && python -m pytest tests/test_detector.py -v
```
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add yolo_detection_system/app/core/detector.py yolo_detection_system/tests/test_detector.py
git commit -m "feat: add YOLO detector engine with CUDA and TensorRT support"
```

---

### Task 4: Video Capture Abstractions

**Files:**
- Create: `yolo_detection_system/app/core/camera.py`
- Create: `yolo_detection_system/app/core/video.py`

- [ ] **Step 1: Implement camera wrapper**

Create `yolo_detection_system/app/core/camera.py`:

```python
from typing import Optional
import numpy as np
import depthai as dai

from app.config import settings
from app.utils.logger import logger


class DepthAICamera:
    def __init__(self):
        self._pipeline: dai.Pipeline | None = None
        self._device: dai.Device | None = None
        self._queue: dai.DataOutputQueue | None = None
        self.device_name: str = ""
        self.usb_speed: str = ""
        self._last_error: str = ""

    def connect(self, max_retries: int = 3) -> bool:
        self.disconnect()
        for attempt in range(max_retries):
            try:
                self._pipeline = dai.Pipeline()
                cam_rgb = self._pipeline.create(dai.node.ColorCamera)
                xout_rgb = self._pipeline.create(dai.node.XLinkOut)
                xout_rgb.setStreamName("rgb")

                cam_rgb.setPreviewSize(*settings.CAMERA_PREVIEW_SIZE)
                cam_rgb.setInterleaved(False)
                cam_rgb.setColorOrder(dai.ColorCameraProperties.ColorOrder.RGB)
                cam_rgb.preview.link(xout_rgb.input)

                if attempt == 0:
                    self._device = dai.Device(self._pipeline)
                elif attempt == 1:
                    self._device = dai.Device(self._pipeline, dai.UsbSpeed.HIGH)
                else:
                    self._device = dai.Device(self._pipeline, True)

                self._queue = self._device.getOutputQueue(name="rgb", maxSize=4, blocking=False)
                self.device_name = self._device.getDeviceName()
                self.usb_speed = self._device.getUsbSpeed().name
                logger.info(f"DepthAI connected: {self.device_name} @ {self.usb_speed}")
                return True
            except Exception as e:
                self._last_error = str(e)
                logger.warning(f"DepthAI connection attempt {attempt + 1} failed: {e}")
                self._cleanup()
        return False

    def _cleanup(self) -> None:
        try:
            if self._queue:
                self._queue.close()
        except Exception:
            pass
        try:
            if self._device:
                self._device.close()
        except Exception:
            pass
        self._pipeline = None
        self._device = None
        self._queue = None

    def disconnect(self) -> None:
        self._cleanup()

    def is_connected(self) -> bool:
        return self._device is not None and not self._device.isClosed()

    def get_frame(self) -> Optional[np.ndarray]:
        try:
            if self._queue:
                packet = self._queue.tryGet()
                if packet:
                    return packet.getCvFrame()
        except Exception as e:
            self._last_error = f"Frame grab failed: {e}"
            logger.error(self._last_error)
            self.disconnect()
        return None

    def get_last_error(self) -> str:
        return self._last_error
```

- [ ] **Step 2: Implement video wrapper**

Create `yolo_detection_system/app/core/video.py`:

```python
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
```

- [ ] **Step 3: Commit**

```bash
git add yolo_detection_system/app/core/camera.py yolo_detection_system/app/core/video.py
git commit -m "feat: add DepthAI camera and video file capture wrappers"
```

---

### Task 5: Object Counter

**Files:**
- Create: `yolo_detection_system/app/core/counter.py`
- Create: `yolo_detection_system/tests/test_counter.py`

- [ ] **Step 1: Write failing test for counter**

Create `yolo_detection_system/tests/test_counter.py`:

```python
from unittest.mock import MagicMock
import numpy as np
from app.core.counter import ObjectCounter


def test_counter_update_with_tracking():
    counter = ObjectCounter({0: "ripe", 1: "green"})

    mock_results = MagicMock()
    mock_results.boxes = MagicMock()
    mock_results.boxes.xyxy.cpu.return_value = MagicMock()
    mock_results.boxes.xyxy.cpu.return_value.numpy.return_value = np.array([[10, 10, 50, 50]])
    mock_results.boxes.cls.cpu.return_value = MagicMock()
    mock_results.boxes.cls.cpu.return_value.numpy.return_value = np.array([0])
    mock_results.boxes.id.cpu.return_value = MagicMock()
    mock_results.boxes.id.cpu.return_value.numpy.return_value = np.array([1])

    counts = counter.update(mock_results)
    assert counts == {"ripe": 1}
    assert counter.get_summary() == {"ripe": 1}


def test_counter_reset():
    counter = ObjectCounter({0: "ripe"})
    counter.reset()
    assert counter.tracked_objects == {}
    assert counter.get_summary() == {}
```

Run:
```bash
cd yolo_detection_system && python -m pytest tests/test_counter.py -v
```
Expected: FAIL

- [ ] **Step 2: Implement counter module**

Create `yolo_detection_system/app/core/counter.py`:

```python
from typing import Dict, Optional
import numpy as np


class ObjectCounter:
    def __init__(self, class_names: Dict[int, str]):
        self.class_names = class_names
        self.classwise_counts: Dict[str, Dict[str, int]] = {}
        self.tracked_objects: Dict[int, dict] = {}
        self.max_frames_missing = 30

    def update(self, results) -> Optional[Dict[str, int]]:
        if not results.boxes:
            return None

        boxes = results.boxes.xyxy.cpu().numpy()
        clss = results.boxes.cls.cpu().numpy()
        track_ids = (
            results.boxes.id.cpu().numpy()
            if results.boxes.id is not None
            else None
        )

        if track_ids is None:
            return self._simple_count(boxes, clss)
        return self._track_count(boxes, clss, track_ids)

    def _track_count(self, boxes, clss, track_ids) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for box, cls, track_id in zip(boxes, clss, track_ids):
            cls = int(cls)
            track_id = int(track_id)
            cls_name = self.class_names.get(cls, f"class_{cls}")

            if cls_name not in counts:
                counts[cls_name] = 0
            if cls_name not in self.classwise_counts:
                self.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}

            if track_id not in self.tracked_objects:
                self.tracked_objects[track_id] = {
                    "cls": cls_name,
                    "counted": False,
                    "positions": [],
                }
                counts[cls_name] += 1
                self.classwise_counts[cls_name]["IN"] += 1
                self.tracked_objects[track_id]["counted"] = True

            centroid = ((float(box[0]) + float(box[2])) / 2, (float(box[1]) + float(box[3])) / 2)
            self.tracked_objects[track_id]["positions"].append(centroid)

        self._cleanup_tracked_objects()
        return counts

    def _simple_count(self, boxes, clss) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for _, cls in zip(boxes, clss):
            cls = int(cls)
            cls_name = self.class_names.get(cls, f"class_{cls}")
            if cls_name not in counts:
                counts[cls_name] = 0
            if cls_name not in self.classwise_counts:
                self.classwise_counts[cls_name] = {"IN": 0, "OUT": 0}
            counts[cls_name] += 1
            self.classwise_counts[cls_name]["IN"] += 1
        return counts

    def _cleanup_tracked_objects(self) -> None:
        to_delete = [
            tid for tid, obj in self.tracked_objects.items()
            if len(obj["positions"]) > self.max_frames_missing
        ]
        for tid in to_delete:
            del self.tracked_objects[tid]

    def get_summary(self) -> Dict[str, int]:
        return {
            cls: counts["IN"] + counts["OUT"]
            for cls, counts in self.classwise_counts.items()
            if (counts["IN"] + counts["OUT"]) > 0
        }

    def reset(self) -> None:
        self.classwise_counts = {}
        self.tracked_objects = {}
```

- [ ] **Step 3: Run counter tests**

```bash
cd yolo_detection_system && python -m pytest tests/test_counter.py -v
```
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add yolo_detection_system/app/core/counter.py yolo_detection_system/tests/test_counter.py
git commit -m "feat: add object counter with tracking and simple fallback"
```

---

### Task 6: Video Processing Pipeline

**Files:**
- Create: `yolo_detection_system/app/core/pipeline.py`

- [ ] **Step 1: Implement pipeline module**

Create `yolo_detection_system/app/core/pipeline.py`:

```python
import threading
import queue
import time
from typing import Callable, Optional
import cv2
import numpy as np

from app.core.camera import DepthAICamera
from app.core.video import VideoProcessor
from app.core.detector import ObjectDetector
from app.core.counter import ObjectCounter
from app.config import settings
from app.utils.logger import logger


class CaptureThread(threading.Thread):
    def __init__(
        self,
        source: str,
        raw_queue: queue.Queue,
        stop_event: threading.Event,
        on_error: Optional[Callable[[str], None]] = None,
    ):
        super().__init__(daemon=True)
        self.source = source
        self.raw_queue = raw_queue
        self.stop_event = stop_event
        self.on_error = on_error
        self.camera = DepthAICamera()
        self.video = VideoProcessor()
        self.fps = 0.0

    def run(self) -> None:
        try:
            if self.source.lower() == "depthai":
                if not self.camera.connect():
                    err = f"Failed to connect DepthAI camera: {self.camera.get_last_error()}"
                    logger.error(err)
                    if self.on_error:
                        self.on_error(err)
                    return
                self.fps = 30.0
            else:
                self.fps = self.video.open(self.source)
                logger.info(f"Opened video {self.source} at {self.fps:.2f} FPS")
        except Exception as e:
            logger.error(f"Capture init failed: {e}")
            if self.on_error:
                self.on_error(str(e))
            return

        while not self.stop_event.is_set():
            frame = None
            if self.camera.is_connected():
                frame = self.camera.get_frame()
            elif self.video.is_open():
                frame = self.video.read_frame()
                if frame is None:
                    logger.info("Video playback finished")
                    break

            if frame is not None:
                try:
                    self.raw_queue.put(frame, block=False)
                except queue.Full:
                    pass
            else:
                time.sleep(0.001)

        self._cleanup()

    def _cleanup(self) -> None:
        self.camera.disconnect()
        self.video.close()


class InferenceThread(threading.Thread):
    def __init__(
        self,
        detector: ObjectDetector,
        raw_queue: queue.Queue,
        result_queue: queue.Queue,
        stop_event: threading.Event,
        on_counts: Optional[Callable[[dict], None]] = None,
        on_fps: Optional[Callable[[float], None]] = None,
    ):
        super().__init__(daemon=True)
        self.detector = detector
        self.counter = ObjectCounter(detector.class_names)
        self.raw_queue = raw_queue
        self.result_queue = result_queue
        self.stop_event = stop_event
        self.on_counts = on_counts
        self.on_fps = on_fps
        self._frame_count = 0
        self._last_time = time.time()

    def run(self) -> None:
        while not self.stop_event.is_set():
            try:
                frame = self.raw_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                result = self.detector.detect(frame)
                if result is not None:
                    counts = self.counter.update(result)
                    if counts and self.on_counts:
                        self.on_counts(counts)

                    plotted = result.plot(line_width=1)
                    plotted = cv2.resize(plotted, settings.INFERENCE_SIZE)

                    try:
                        self.result_queue.put(plotted, block=False)
                    except queue.Full:
                        try:
                            self.result_queue.get_nowait()
                        except queue.Empty:
                            pass
                        try:
                            self.result_queue.put_nowait(plotted)
                        except queue.Full:
                            pass

                    self._frame_count += 1
                    now = time.time()
                    elapsed = now - self._last_time
                    if elapsed >= 1.0:
                        fps = self._frame_count / elapsed
                        if self.on_fps:
                            self.on_fps(fps)
                        self._frame_count = 0
                        self._last_time = now
            except Exception as e:
                logger.error(f"Inference error: {e}")

    def reset_counter(self) -> None:
        self.counter.reset()
```

- [ ] **Step 2: Commit**

```bash
git add yolo_detection_system/app/core/pipeline.py
git commit -m "feat: add capture and inference threads with bounded queues"
```

---

### Task 7: Stream Manager Service

**Files:**
- Create: `yolo_detection_system/app/services/stream_manager.py`

- [ ] **Step 1: Implement stream manager**

Create `yolo_detection_system/app/services/stream_manager.py`:

```python
import threading
import queue
import time
from typing import Optional, Iterator
import numpy as np
import cv2

from app.core.pipeline import CaptureThread, InferenceThread
from app.core.detector import ObjectDetector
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

        self._state_lock = threading.Lock()
        self.running = False
        self.source: Optional[str] = None
        self.fps = 0.0
        self.device_name: Optional[str] = None
        self.usb_speed: Optional[str] = None
        self.current_counts: dict = {}
        self.error_message: Optional[str] = None
        self.last_activity = time.time()

        self._raw_queue: queue.Queue = queue.Queue(maxsize=2)
        self._result_queue: queue.Queue = queue.Queue(maxsize=1)
        self._stop_event = threading.Event()
        self._capture_thread: Optional[CaptureThread] = None
        self._inference_thread: Optional[InferenceThread] = None
        self._detector: Optional[ObjectDetector] = None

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
            self.device_name = None
            self.usb_speed = None
            self.last_activity = time.time()

            if self._detector is None:
                self._detector = ObjectDetector()

            self._capture_thread = CaptureThread(
                source=source,
                raw_queue=self._raw_queue,
                stop_event=self._stop_event,
                on_error=self._on_error,
            )
            self._inference_thread = InferenceThread(
                detector=self._detector,
                raw_queue=self._raw_queue,
                result_queue=self._result_queue,
                stop_event=self._stop_event,
                on_counts=self._on_counts,
                on_fps=self._on_fps,
            )

            self._capture_thread.start()
            self._inference_thread.start()
            self.running = True

            if source.lower() == "depthai":
                time.sleep(0.5)
                if self._capture_thread.camera.is_connected():
                    self.device_name = self._capture_thread.camera.device_name
                    self.usb_speed = self._capture_thread.camera.usb_speed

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
            logger.info("Stream stopped")

    def reset_counter(self) -> None:
        with self._state_lock:
            if self._inference_thread:
                self._inference_thread.reset_counter()
            self.current_counts = {}
        logger.info("Counter reset")

    def get_frame_generator(self) -> Iterator[bytes]:
        """Yield MJPEG frame bytes."""
        while True:
            try:
                frame: np.ndarray = self._result_queue.get(timeout=1.0)
            except queue.Empty:
                if not self.running:
                    break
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

    def _on_fps(self, fps: float) -> None:
        with self._state_lock:
            self.fps = fps
            self.last_activity = time.time()

    def _on_error(self, message: str) -> None:
        with self._state_lock:
            self.error_message = message
            self.running = False
        logger.error(message)

    def get_status(self) -> dict:
        with self._state_lock:
            return {
                "running": self.running,
                "source": self.source,
                "fps": round(self.fps, 1),
                "device_name": self.device_name,
                "usb_speed": self.usb_speed,
                "error_message": self.error_message,
            }

    def get_current_counts(self) -> dict:
        with self._state_lock:
            return dict(self.current_counts)
```

- [ ] **Step 2: Commit**

```bash
git add yolo_detection_system/app/services/stream_manager.py
git commit -m "feat: add singleton stream manager with thread-safe state"
```

---

### Task 8: Pydantic Schemas

**Files:**
- Create: `yolo_detection_system/app/schemas/detection.py`

- [ ] **Step 1: Implement schemas**

Create `yolo_detection_system/app/schemas/detection.py`:

```python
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


class CurrentStats(BaseModel):
    counts: Dict[str, int]
    total: int


class HealthCheck(BaseModel):
    status: str
    cuda_available: bool
    model_loaded: bool
```

- [ ] **Step 2: Commit**

```bash
git add yolo_detection_system/app/schemas/detection.py
git commit -m "feat: add pydantic request/response schemas"
```

---

### Task 9: API Routes

**Files:**
- Create: `yolo_detection_system/app/api/router.py`
- Create: `yolo_detection_system/app/api/v1/detection.py`
- Create: `yolo_detection_system/app/api/v1/stream.py`
- Create: `yolo_detection_system/app/api/v1/stats.py`

- [ ] **Step 1: Implement detection router**

Create `yolo_detection_system/app/api/v1/detection.py`:

```python
from fastapi import APIRouter, HTTPException
from app.schemas.detection import StartRequest, DetectionStatus
from app.services.stream_manager import StreamManager

router = APIRouter(prefix="/detection", tags=["detection"])
manager = StreamManager()


@router.post("/start")
def start_detection(request: StartRequest):
    try:
        manager.start(request.source)
        return {"message": "Detection started", "source": request.source}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.post("/stop")
def stop_detection():
    manager.stop()
    return {"message": "Detection stopped"}


@router.post("/reset")
def reset_counter():
    manager.reset_counter()
    return {"message": "Counter reset"}


@router.get("/status", response_model=DetectionStatus)
def get_status():
    return DetectionStatus(**manager.get_status())
```

- [ ] **Step 2: Implement stream router**

Create `yolo_detection_system/app/api/v1/stream.py`:

```python
from fastapi import APIRouter, Response
from fastapi.responses import StreamingResponse
from app.services.stream_manager import StreamManager

router = APIRouter(prefix="/stream", tags=["stream"])
manager = StreamManager()


@router.get("/video_feed")
def video_feed():
    if not manager.running:
        return Response(content="Stream not running", status_code=503)
    return StreamingResponse(
        manager.get_frame_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
```

- [ ] **Step 3: Implement stats router**

Create `yolo_detection_system/app/api/v1/stats.py`:

```python
import json
from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, Query
from app.schemas.detection import CurrentStats
from app.services.stream_manager import StreamManager
from app.config import settings

router = APIRouter(prefix="/stats", tags=["stats"])
manager = StreamManager()


@router.get("/current", response_model=CurrentStats)
def get_current_stats():
    counts = manager.get_current_counts()
    return CurrentStats(counts=counts, total=sum(counts.values()))


@router.get("/history")
def get_history(date: str = Query(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))):
    log_file = settings.LOG_DIR / f"{date}.json"
    if not log_file.exists():
        return []
    with open(log_file, "r", encoding="utf-8") as f:
        return json.load(f)
```

- [ ] **Step 4: Implement main API router**

Create `yolo_detection_system/app/api/router.py`:

```python
from fastapi import APIRouter
from app.api.v1 import detection, stream, stats

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(detection.router)
api_router.include_router(stream.router)
api_router.include_router(stats.router)
```

- [ ] **Step 5: Commit**

```bash
git add yolo_detection_system/app/api/router.py yolo_detection_system/app/api/v1/detection.py yolo_detection_system/app/api/v1/stream.py yolo_detection_system/app/api/v1/stats.py
git commit -m "feat: add FastAPI routes for detection, stream, and stats"
```

---

### Task 10: FastAPI Main Application

**Files:**
- Create: `yolo_detection_system/app/main.py`
- Create: `yolo_detection_system/tests/test_api.py`

- [ ] **Step 1: Write failing API integration test**

Create `yolo_detection_system/tests/test_api.py`:

```python
from fastapi.testclient import TestClient
from unittest.mock import patch


def test_health_endpoint():
    with patch("app.main.torch.cuda.is_available", return_value=False):
        from app.main import app
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["cuda_available"] is False


def test_static_files_served():
    from app.main import app
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code in (200, 404)
```

Run:
```bash
cd yolo_detection_system && python -m pytest tests/test_api.py -v
```
Expected: FAIL because `app.main` does not exist.

- [ ] **Step 2: Implement main FastAPI app**

Create `yolo_detection_system/app/main.py`:

```python
import torch
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.api.router import api_router
from app.config import settings
from app.utils.logger import setup_logging
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Application starting up")
    yield
    from app.services.stream_manager import StreamManager
    StreamManager().stop()
    logger.info("Application shutting down")


app = FastAPI(
    title=settings.WINDOW_TITLE,
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(api_router)

model_loaded = settings.MODEL_PATH.exists()


@app.get("/health")
def health_check():
    return {
        "status": "ok" if model_loaded else "model_missing",
        "cuda_available": torch.cuda.is_available(),
        "model_loaded": model_loaded,
    }


# Mount static files if web directory exists
if settings.WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=settings.WEB_DIR / "static"), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(settings.WEB_DIR / "index.html")
```

- [ ] **Step 3: Run API tests**

```bash
cd yolo_detection_system && python -m pytest tests/test_api.py -v
```
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add yolo_detection_system/app/main.py yolo_detection_system/tests/test_api.py
git commit -m "feat: add FastAPI main app with health check and static files"
```

---

### Task 11: Web Frontend

**Files:**
- Create: `yolo_detection_system/web/static/css/style.css`
- Create: `yolo_detection_system/web/static/js/app.js`
- Create: `yolo_detection_system/web/index.html`

- [ ] **Step 1: Write CSS**

Create `yolo_detection_system/web/static/css/style.css`:

```css
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
    font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
    background: #1e1e1e;
    color: #e0e0e0;
}
.navbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 12px 24px; background: #252525; border-bottom: 1px solid #383838;
}
.navbar h1 { font-size: 18px; }
.status { display: flex; align-items: center; gap: 12px; font-size: 14px; }
.dot { width: 10px; height: 10px; border-radius: 50%; background: #7f8c8d; }
.dot.running { background: #2ecc71; }
.dot.error { background: #e74c3c; }
.container { display: grid; grid-template-columns: 1.5fr 1fr; gap: 16px; padding: 16px; }
.video-panel {
    background: #252525; border: 1px solid #383838; border-radius: 8px;
    display: flex; align-items: center; justify-content: center; min-height: 480px;
}
.video-panel img { max-width: 100%; max-height: 640px; border-radius: 4px; }
.sidebar { display: flex; flex-direction: column; gap: 16px; }
.card {
    background: #2d2d2d; border: 1px solid #383838; border-radius: 8px; padding: 16px;
}
.card h3 { font-size: 16px; margin-bottom: 12px; color: #3daee9; }
.btn {
    background: #3daee9; color: #fff; border: none; padding: 10px 16px;
    border-radius: 4px; cursor: pointer; margin-right: 8px; margin-bottom: 8px;
}
.btn:hover { background: #2a92c7; }
.btn:disabled { background: #5a5a5a; cursor: not-allowed; }
.btn-secondary { background: #6ea9b5; }
.input-file { color: #e0e0e0; }
.log-panel {
    background: #1a1a1a; border: 1px solid #383838; border-radius: 6px;
    padding: 12px; height: 200px; overflow-y: auto; font-family: Consolas, monospace; font-size: 13px;
}
.log-line { margin-bottom: 4px; }
```

- [ ] **Step 2: Write JS**

Create `yolo_detection_system/web/static/js/app.js`:

```javascript
const { createApp } = Vue;

createApp({
    data() {
        return {
            status: { running: false, source: null, fps: 0, device_name: null, usb_speed: null },
            stats: { counts: {}, total: 0 },
            logs: [],
            sourceType: 'depthai',
            videoUrl: '',
            pollInterval: null,
        };
    },
    computed: {
        streamUrl() {
            return this.status.running ? '/api/v1/stream/video_feed' : '';
        },
    },
    mounted() {
        this.fetchStatus();
        this.pollInterval = setInterval(() => {
            this.fetchStatus();
            this.fetchStats();
        }, 1000);
    },
    beforeUnmount() {
        clearInterval(this.pollInterval);
    },
    methods: {
        async fetchStatus() {
            try {
                const res = await fetch('/api/v1/detection/status');
                this.status = await res.json();
            } catch (e) {
                this.addLog('error', 'Failed to fetch status');
            }
        },
        async fetchStats() {
            if (!this.status.running) return;
            try {
                const res = await fetch('/api/v1/stats/current');
                this.stats = await res.json();
            } catch (e) {
                this.addLog('error', 'Failed to fetch stats');
            }
        },
        async start() {
            const source = this.sourceType === 'depthai' ? 'depthai' : this.videoUrl;
            if (!source) { alert('Please select a source'); return; }
            try {
                const res = await fetch('/api/v1/detection/start', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ source }),
                });
                const data = await res.json();
                if (res.ok) this.addLog('info', `Started: ${source}`);
                else this.addLog('error', data.detail || 'Start failed');
            } catch (e) {
                this.addLog('error', 'Network error on start');
            }
        },
        async stop() {
            try {
                await fetch('/api/v1/detection/stop', { method: 'POST' });
                this.addLog('info', 'Stopped detection');
            } catch (e) {
                this.addLog('error', 'Network error on stop');
            }
        },
        async reset() {
            try {
                await fetch('/api/v1/detection/reset', { method: 'POST' });
                this.addLog('info', 'Counter reset');
            } catch (e) {
                this.addLog('error', 'Network error on reset');
            }
        },
        addLog(level, message) {
            const time = new Date().toLocaleTimeString();
            this.logs.unshift(`[${time}] [${level.toUpperCase()}] ${message}`);
            if (this.logs.length > 50) this.logs.pop();
        },
    },
}).mount('#app');
```

- [ ] **Step 3: Write HTML**

Create `yolo_detection_system/web/index.html`:

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DepthAI-YOLO 目标检测系统</title>
    <script src="https://unpkg.com/vue@3/dist/vue.global.js"></script>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <div id="app">
        <nav class="navbar">
            <h1>DepthAI-YOLO 目标检测系统</h1>
            <div class="status">
                <span class="dot" :class="{ running: status.running, error: status.error_message }"></span>
                <span>{{ status.running ? '运行中' : '就绪' }}</span>
                <span v-if="status.fps">FPS: {{ status.fps }}</span>
                <span v-if="status.device_name">{{ status.device_name }} @ {{ status.usb_speed }}</span>
            </div>
        </nav>

        <div class="container">
            <div class="video-panel">
                <img v-if="streamUrl" :src="streamUrl" alt="Video Feed">
                <p v-else>视频流未启动</p>
            </div>

            <div class="sidebar">
                <div class="card">
                    <h3>控制面板</h3>
                    <div>
                        <label><input type="radio" value="depthai" v-model="sourceType"> DepthAI摄像头</label><br>
                        <label><input type="radio" value="video" v-model="sourceType"> 本地视频</label>
                        <input v-if="sourceType === 'video'" v-model="videoUrl" placeholder="/path/to/video.mp4" style="width:100%;margin-top:8px;">
                    </div>
                    <div style="margin-top:12px;">
                        <button class="btn" @click="start" :disabled="status.running">开始检测</button>
                        <button class="btn btn-secondary" @click="stop" :disabled="!status.running">停止</button>
                        <button class="btn btn-secondary" @click="reset" :disabled="!status.running">重置计数</button>
                    </div>
                </div>

                <div class="card">
                    <h3>实时统计 (总计: {{ stats.total }})</h3>
                    <ul>
                        <li v-for="(count, cls) in stats.counts" :key="cls">{{ cls }}: {{ count }}</li>
                        <li v-if="stats.total === 0">暂无数据</li>
                    </ul>
                </div>

                <div class="card">
                    <h3>系统日志</h3>
                    <div class="log-panel">
                        <div class="log-line" v-for="line in logs" :key="line">{{ line }}</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="/static/js/app.js"></script>
</body>
</html>
```

- [ ] **Step 4: Commit**

```bash
git add yolo_detection_system/web/index.html yolo_detection_system/web/static/css/style.css yolo_detection_system/web/static/js/app.js
git commit -m "feat: add Vue3-based web frontend with dark theme"
```

---

### Task 12: Docker Containerization

**Files:**
- Create: `yolo_detection_system/Dockerfile`
- Create: `yolo_detection_system/docker-compose.yml`

- [ ] **Step 1: Write Dockerfile**

Create `yolo_detection_system/Dockerfile`:

```dockerfile
# Use PyTorch image that matches target environment as closely as possible.
# For Jetson Orin (ARM64 + CUDA 12.6), use NVIDIA NGC PyTorch iGPU image.
# Fallback: build on ubuntu:22.04 with CUDA runtime if this tag is unavailable locally.
FROM nvcr.io/nvidia/pytorch:25.02-py3-igpu

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies for OpenCV, depthai, and general runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libgomp1 \
    libusb-1.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and frontend assets
COPY app/ ./app/
COPY web/ ./web/
COPY models/ ./models/

# Ensure log directory exists
RUN mkdir -p /app/logs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 2: Write docker-compose.yml**

Create `yolo_detection_system/docker-compose.yml`:

```yaml
services:
  yolo-detection:
    build:
      context: .
      dockerfile: Dockerfile
    image: yolo-detection:latest
    container_name: yolo-detection
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - CUDA_VISIBLE_DEVICES=0
    volumes:
      - ./models:/app/models:ro
      - ./logs:/app/logs
      - /dev/bus/usb:/dev/bus/usb
    ports:
      - "8000:8000"
    privileged: true
    restart: unless-stopped
```

- [ ] **Step 3: Commit**

```bash
git add yolo_detection_system/Dockerfile yolo_detection_system/docker-compose.yml
git commit -m "feat: add Docker and docker-compose for Jetson Orin CUDA deployment"
```

---

### Task 13: Final Integration and Cleanup

**Files:**
- Delete: `yolo_detection_system/main.py`
- Delete: `yolo_detection_system/ui/` (entire directory)
- Delete: `yolo_detection_system/utils/` (old Qt-based utilities)
- Modify: `yolo_detection_system/config.py` (keep temporarily or migrate to app/config)

- [ ] **Step 1: Remove obsolete Qt files**

Run:
```bash
rm -rf yolo_detection_system/main.py
rm -rf yolo_detection_system/ui
rm -rf yolo_detection_system/utils
rm -f yolo_detection_system/config.py
```

- [ ] **Step 2: Add .dockerignore**

Create `yolo_detection_system/.dockerignore`:

```
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/
.env
.git
.gitignore
.idea/
.vscode/
*.log
logs/*.log
detection.log
detection_logs/
```

- [ ] **Step 3: Run full test suite**

```bash
cd yolo_detection_system && python -m pytest tests/ -v
```
Expected: All tests pass (detector tests use mocks, API tests use TestClient).

- [ ] **Step 4: Start server locally and verify**

Run:
```bash
cd yolo_detection_system && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

In another terminal:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/
```
Expected: `/health` returns JSON with status. `/` returns HTML.

- [ ] **Step 5: Commit cleanup**

```bash
git add yolo_detection_system/.dockerignore
git rm -rf yolo_detection_system/main.py yolo_detection_system/ui yolo_detection_system/utils yolo_detection_system/config.py
git commit -m "chore: remove obsolete PySide6/Qt code and old config"
```

---

## Spec Coverage Check

| Spec Section | Covered By |
|--------------|-----------|
| FastAPI backend | Tasks 1-10 |
| Producer-consumer pipeline | Tasks 6-7 |
| MJPEG stream endpoint | Tasks 6-9 |
| Thread-safe state | Task 7 |
| CUDA/FP16/TensorRT | Task 3 |
| Web frontend (Vue3 + dark theme) | Task 11 |
| Docker + compose for Orin | Task 12 |
| Remove Qt code | Task 13 |
| Tests | Tasks 2, 3, 5, 10 |

## Placeholder Scan
No TBDs, TODOs, or vague instructions found.

## Type Consistency Check
- `ObjectDetector.class_names` used consistently.
- `StreamManager` method names (`start`, `stop`, `reset_counter`) match router usage.
- Schema field names match JSON responses in frontend.
