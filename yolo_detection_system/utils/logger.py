import logging
from PySide6 import  QtWidgets

from yolo_detection_system.config import Config


class QtLogHandler(logging.Handler):
    """将日志消息转发到Qt信号"""

    def __init__(self, signal):
        super().__init__()
        self.signal = signal

    def emit(self, record):
        msg = self.format(record)
        self.signal.emit(msg)


class LogPanel(QtWidgets.QGroupBox):
    def __init__(self):
        super().__init__("系统日志")
        self._setup_ui()
        self.log_handler = QtLogHandler(self.append_log)
        self.log_handler.setFormatter(
            logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        )

    def _setup_ui(self):
        """设置日志面板布局"""
        layout = QtWidgets.QVBoxLayout()
        self.text_log = QtWidgets.QTextBrowser()
        self.text_log.setMinimumHeight(150)
        layout.addWidget(self.text_log)
        self.setLayout(layout)

    def append_log(self, message):
        """添加日志消息"""
        self.text_log.append(message)
        self.text_log.verticalScrollBar().setValue(
            self.text_log.verticalScrollBar().maximum()
        )


def setup_logging():
    """配置日志系统"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(Config.LOG_FILE)
        ]
    )
    return logging.getLogger('YOLO_Detection')
