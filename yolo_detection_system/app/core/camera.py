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
