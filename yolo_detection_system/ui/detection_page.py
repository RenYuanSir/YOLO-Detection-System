from PySide6 import QtWidgets

from yolo_detection_system.ui.components.control_panel import ControlPanel
from yolo_detection_system.ui.components.video_frame import VideoFrame


class DetectionPage(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self._setup_ui()

    def _setup_ui(self):
        layout = QtWidgets.QVBoxLayout()

        # 视频显示区域
        self.video_frame = VideoFrame()
        layout.addWidget(self.video_frame)

        # 控制面板
        self.control_panel = ControlPanel()
        layout.addWidget(self.control_panel)

        self.setLayout(layout)
