from PySide6 import QtWidgets, QtGui, QtCore
import cv2
import numpy as np


class VideoFrame(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.target_size = (640, 640)
        self._setup_ui()


    def _setup_ui(self):
        """设置视频显示布局"""
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # 原始视频标签
        self.original_label = QtWidgets.QLabel("原始视频")
        self.original_label.setFixedSize(*self.target_size)
        self.original_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.original_label.setStyleSheet("""
            QLabel {
                background-color: black;
                color: white;
                font: bold 16px;
                border: 1px solid #d3d3d3;
            }
        """)

        # 处理后的视频标签
        self.processed_label = QtWidgets.QLabel("检测结果")
        self.processed_label.setFixedSize(*self.target_size)
        self.processed_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.processed_label.setStyleSheet("""
            QLabel {
                background-color: black;
                color: white;
                font: bold 16px;
                border: 1px solid #d3d3d3;
            }
        """)

        layout.addWidget(self.original_label)
        layout.addWidget(self.processed_label)

    def update_original_frame(self, frame):
        """更新原始视频帧，自动处理所有输入格式"""
        if frame is not None:
            frame = self._ensure_rgb(frame)
            self._display_frame(self.original_label, frame)

    def update_processed_frame(self, frame):
        """更新处理后的视频帧，自动处理所有输入格式"""
        if frame is not None:
            frame = self._ensure_rgb(frame)
            self._display_frame(self.processed_label, frame)

    def _ensure_rgb(self, frame):
        """
        确保任何输入格式都转换为RGB
        支持以下输入格式：
        - 灰度图 (H,W)
        - BGR (H,W,3)
        - BGRA (H,W,4)
        - RGB (H,W,3) - 直接通过
        """
        # 检查帧有效性
        if frame is None or frame.size == 0:
            return np.zeros((*self.target_size, 3), dtype=np.uint8)

        # 统一处理所有可能的输入格式
        if len(frame.shape) == 2:  # 灰度图
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        elif frame.shape[2] == 4:  # 带alpha通道
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
        elif frame.shape[2] == 3:  # 3通道图像
            pass

        # 调整大小
        return cv2.resize(frame, self.target_size, interpolation=cv2.INTER_LINEAR)


    def _display_frame(self, label, frame):
        """显示帧到指定标签"""
        h, w = frame.shape[:2]
        bytes_per_line = 3 * w
        q_img = QtGui.QImage(
            frame.data,
            w,
            h,
            bytes_per_line,
            QtGui.QImage.Format.Format_RGB888
        )
        label.setPixmap(QtGui.QPixmap.fromImage(q_img))

    def clear(self):
        """清除显示"""
        self.original_label.clear()
        self.processed_label.clear()
        self.original_label.setText("原始视频")
        self.processed_label.setText("检测结果")

    def clear_processed(self):
        """仅清空处理后的显示"""
        self.processed_label.clear()
        self.processed_label.setText("检测结果")