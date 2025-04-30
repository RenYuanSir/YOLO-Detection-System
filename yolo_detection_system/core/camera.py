import depthai as dai
import cv2
import time
from typing import Optional
from yolo_detection_system.config import Config


class DepthAICamera:
    def __init__(self):
        self._reset_state()
        self._preferred_usb_speed = dai.UsbSpeed.SUPER
        self._openvino_version = dai.OpenVINO.Version.VERSION_2021_4
        self._output_format = dai.ColorCameraProperties.ColorOrder.RGB

    def _reset_state(self):
        """完全重置所有状态"""
        self.pipeline = None
        self.device = None
        self.q_rgb = None
        self.device_name = ""
        self.usb_speed = ""
        self._last_error = ""

    def connect(self, max_retries=3) -> bool:
        """带延迟的重试机制"""
        self.disconnect()  # 确保先断开现有连接

        for attempt in range(max_retries):
            try:
                if attempt > 0:
                    time.sleep(0.5 * attempt)  # 指数退避

                self._reset_state()
                self.pipeline = dai.Pipeline()

                # 配置相机节点
                cam_rgb = self.pipeline.create(dai.node.ColorCamera)
                xout_rgb = self.pipeline.create(dai.node.XLinkOut)
                xout_rgb.setStreamName("rgb")

                cam_rgb.setPreviewSize(*Config.CAMERA_PREVIEW_SIZE)
                cam_rgb.setInterleaved(False)
                cam_rgb.setColorOrder(dai.ColorCameraProperties.ColorOrder.RGB)
                cam_rgb.preview.link(xout_rgb.input)

                # 根据尝试次数选择连接方式
                if attempt == 0:
                    self.device = dai.Device(self.pipeline)
                elif attempt == 1:
                    self.device = dai.Device(self.pipeline, dai.UsbSpeed.HIGH)
                else:
                    self.device = dai.Device(self.pipeline, True)  # USB2模式

                self.q_rgb = self.device.getOutputQueue(name="rgb", maxSize=4, blocking=False)
                self.device_name = self.device.getDeviceName()
                self.usb_speed = self.device.getUsbSpeed().name
                return True

            except Exception as e:
                self._last_error = str(e)
                self._cleanup()
                continue

        return False

    def _cleanup(self):
        """彻底清理资源"""
        try:
            if hasattr(self, 'q_rgb') and self.q_rgb:
                self.q_rgb.close()
        except:
            pass

        try:
            if hasattr(self, 'device') and self.device:
                self.device.close()
        except:
            pass

        self._reset_state()

    def disconnect(self):
        """断开连接"""
        self._cleanup()
        time.sleep(0.5)  # 确保资源释放

    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.device is not None and not self.device.isClosed()

    def get_frame(self) -> Optional[cv2.Mat]:
        """安全获取帧（根据输出格式处理）"""
        try:
            if self.q_rgb:
                frame = self.q_rgb.tryGet()
                if frame:
                    cv_frame = frame.getCvFrame()
                    # 只有BGR输出才需要转换
                    if self._output_format == dai.ColorCameraProperties.ColorOrder.BGR:
                        return cv2.cvtColor(cv_frame, cv2.COLOR_BGR2RGB)
                    return cv_frame
        except Exception as e:
            self._last_error = f"获取帧失败: {str(e)}"
            self.disconnect()
        return None

    def get_last_error(self) -> str:
        """获取最后错误信息"""
        return self._last_error
