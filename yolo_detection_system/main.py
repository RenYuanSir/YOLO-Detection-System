import sys
from PySide6 import QtWidgets
from ui.window import MainWindow
from config import Config


def main():
    # 设置环境变量
    import os
    os.environ['YOLO_VERBOSE'] = 'False'

    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.setWindowTitle(Config.WINDOW_TITLE)
    window.resize(*Config.WINDOW_SIZE)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
