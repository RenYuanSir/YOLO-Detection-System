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
        on_finished: Optional[Callable[[], None]] = None,
    ):
        super().__init__(daemon=True)
        self.source = source
        self.raw_queue = raw_queue
        self.stop_event = stop_event
        self.on_error = on_error
        self.on_finished = on_finished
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
        finally:
            if not self.camera.is_connected() and not self.video.is_open():
                self._cleanup()

        if self.video.is_open() and self.fps > 0:
            frame_interval = 1.0 / self.fps
            next_frame_time = time.time()
            while not self.stop_event.is_set():
                frame = self.video.read_frame()
                if frame is None:
                    logger.info("Video playback finished")
                    if self.on_finished:
                        self.on_finished()
                    break
                # Pace video reading to maintain original frame rate
                now = time.time()
                if now < next_frame_time:
                    time.sleep(next_frame_time - now)
                next_frame_time += frame_interval
                try:
                    self.raw_queue.put(frame, block=False)
                except queue.Full:
                    pass
        else:
            while not self.stop_event.is_set():
                frame = None
                if self.camera.is_connected():
                    frame = self.camera.get_frame()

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
        on_inference_time: Optional[Callable[[float], None]] = None,
    ):
        super().__init__(daemon=True)
        self.detector = detector
        self.counter = ObjectCounter(detector.class_names)
        self.raw_queue = raw_queue
        self.result_queue = result_queue
        self.stop_event = stop_event
        self.on_counts = on_counts
        self.on_fps = on_fps
        self.on_inference_time = on_inference_time
        self._frame_count = 0
        self._last_time = time.time()

    def run(self) -> None:
        while not self.stop_event.is_set():
            try:
                frame = self.raw_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            try:
                t0 = time.time()
                result = self.detector.detect(frame)
                inference_time = (time.time() - t0) * 1000.0
                if self.on_inference_time:
                    self.on_inference_time(inference_time)
                if result is not None:
                    counts = self.counter.update(result)
                    if counts and self.on_counts:
                        self.on_counts(counts)

                    plotted = result.plot(line_width=1)
                    plotted = cv2.resize(plotted, settings.INFERENCE_SIZE)

                    # Replace oldest result if queue is full (keep-latest semantics)
                    if self.result_queue.full():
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
            finally:
                self.raw_queue.task_done()

    def reset_counter(self) -> None:
        self.counter.reset()
