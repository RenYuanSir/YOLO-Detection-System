from PySide6 import QtWidgets, QtGui, QtCore
from yolo_detection_system.config import Config


class ControlPanel(QtWidgets.QGroupBox):
    def __init__(self):
        super().__init__("控制面板")
        self._setup_ui()

    def _setup_ui(self):
        """设置控制面板布局"""
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(10, 15, 10, 10)

        # 创建带图标的按钮
        icon_size = QtCore.QSize(24, 24)

        self.video_btn = QtWidgets.QPushButton()
        self.video_btn.setIcon(QtGui.QIcon(str(Config.ICONS_DIR / "video.png")))
        self.video_btn.setIconSize(icon_size)
        self.video_btn.setText(" 视频文件")
        self.video_btn.setMinimumHeight(30)  # 建议值
        self.video_btn.setStyleSheet("""
            text-align: left;
            padding-left: 10px;
            padding-top: 8px;
            padding-bottom: 8px;
        """)

        self.cam_btn = QtWidgets.QPushButton()
        self.cam_btn.setIcon(QtGui.QIcon(str(Config.ICONS_DIR / "camera.png")))
        self.cam_btn.setIconSize(icon_size)
        self.cam_btn.setText(" DepthAI摄像头")
        self.cam_btn.setMinimumHeight(30)  # 建议值
        self.cam_btn.setStyleSheet("""
            text-align: left;
            padding-left: 10px;
            padding-top: 8px;
            padding-bottom: 8px;
        """)

        self.stop_btn = QtWidgets.QPushButton()
        self.stop_btn.setIcon(QtGui.QIcon(str(Config.ICONS_DIR / "stop.png")))
        self.stop_btn.setIconSize(icon_size)
        self.stop_btn.setText(" 停止检测")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setMinimumHeight(30)  # 建议值
        self.stop_btn.setStyleSheet("""
            text-align: left;
            padding-left: 10px;
            padding-top: 8px;
            padding-bottom: 8px;
        """)

        self.reset_btn = QtWidgets.QPushButton()
        self.reset_btn.setIcon(QtGui.QIcon(str(Config.ICONS_DIR / "reset.png")))
        self.reset_btn.setText(" 重置计数")
        self.reset_btn.setEnabled(False)  # 默认禁用

        # 统一按钮样式
        for btn in [self.video_btn, self.cam_btn, self.stop_btn,self.reset_btn]:
            btn.setFixedHeight(30)
            btn.setStyleSheet("text-align:left; padding-left:10px;")

        layout.addWidget(self.video_btn)
        layout.addWidget(self.cam_btn)
        layout.addWidget(self.stop_btn)
        layout.addWidget(self.reset_btn)

        # 添加空白区域使按钮居中
        layout.addStretch()

        # 添加模型信息
        model_info = QtWidgets.QLabel("当前模型: yolov12n(v5.0)")
        model_info.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(model_info)

        self.setLayout(layout)

    def set_buttons_state(self, camera=None, video=None, stop=None ,reset=None):
        """设置按钮状态"""
        if camera is not None:
            self.cam_btn.setEnabled(camera)
        if video is not None:
            self.video_btn.setEnabled(video)
        if stop is not None:
            self.stop_btn.setEnabled(stop)
        if reset is not None:
            self.reset_btn.setEnabled(reset)
