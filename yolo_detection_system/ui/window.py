from PySide6 import QtWidgets, QtCore, QtGui
from yolo_detection_system.core.detector import ObjectDetector
from yolo_detection_system.core.counter import ObjectCounter
from yolo_detection_system.core.camera import DepthAICamera
from yolo_detection_system.core.video import VideoProcessor
from yolo_detection_system.ui.components.video_frame import VideoFrame
from yolo_detection_system.ui.components.control_panel import ControlPanel
from yolo_detection_system.ui.log_viewer import LogViewerPage
from yolo_detection_system.ui.stats_viewer import StatsViewerPage
from yolo_detection_system.utils.data_logger import DataLogger
from yolo_detection_system.utils.logger import LogPanel
from yolo_detection_system.ui.style import app_style
from yolo_detection_system.utils.logger import setup_logging
from yolo_detection_system.config import Config
import cv2
import time


class MainWindow(QtWidgets.QMainWindow):
    update_log_signal = QtCore.Signal(str)
    update_frame_signal = QtCore.Signal(object)
    update_result_signal = QtCore.Signal(object)

    def __init__(self):
        super().__init__()

        # 初始化核心组件
        self.detector = ObjectDetector()
        self.camera = DepthAICamera()
        self.video_processor = VideoProcessor()
        self.counter = ObjectCounter(self.detector.model.names)
        self.logger = setup_logging()

        # 状态变量
        self.device_status = "disconnected"  # disconnected/connecting/connected/error
        self.detection_status = "idle"  # idle/processing
        self.frame_counter = 0
        self.fps = 0
        self.last_time = time.time()

        # 初始化UI
        self._setup_ui()  # 1. 创建组件
        self._setup_pages()  # 2. 构建页面结构
        self._setup_connections()
        self._setup_timers()
        self._setup_menu()
        self._setup_status_bar()

        # 初始状态
        self._update_status()

        # 连接重置信号
        self.control_panel.reset_btn.clicked.connect(self.reset_detection)

        #数据记录器
        self.data_logger = DataLogger()
        self.final_counts = None  # 用于保存最终统计结果

    def _setup_ui(self):
        """设置主界面"""
        self.setWindowIcon(QtGui.QIcon(str(Config.ICONS_DIR / "icon2.1-L.png")))
        self.setStyleSheet(app_style())

        # 初始化核心组件（不创建布局）
        self.video_frame = VideoFrame()
        self.log_panel = LogPanel()
        self.control_panel = ControlPanel()

    def _setup_pages(self):
        """设置多页面系统"""
        self.stack = QtWidgets.QStackedWidget()
        self.log_viewer = LogViewerPage(self)
        self.stats_viewer = StatsViewerPage(self)

        # 创建容器widget作为主页面
        main_page = QtWidgets.QWidget()
        main_layout = QtWidgets.QVBoxLayout(main_page)

        # 添加原有视频和控制面板
        main_layout.addWidget(self.video_frame)

        # 添加底部面板（保持和_setup_ui一致）
        bottom_panel = QtWidgets.QWidget()
        bottom_layout = QtWidgets.QHBoxLayout(bottom_panel)
        bottom_layout.addWidget(self.log_panel, stretch=3)
        bottom_layout.addWidget(self.control_panel, stretch=2)
        main_layout.addWidget(bottom_panel)

        # 添加到堆栈
        self.stack.addWidget(main_page)
        self.stack.addWidget(LogViewerPage(self))
        self.stack.addWidget(self.stats_viewer)

        # 只设置一次中央部件
        self.setCentralWidget(self.stack)

    def _setup_menu(self):
        menubar = self.menuBar()

        # 导航菜单
        nav_menu = menubar.addMenu("导航")
        nav_menu.addAction("主检测页面", lambda: self.stack.setCurrentIndex(0))
        nav_menu.addAction("查看日志", lambda: self.stack.setCurrentIndex(1))

        # 文件菜单
        file_menu = menubar.addMenu("文件")
        file_menu.addAction("导出日志", self._handle_export)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        help_menu.addAction("关于", self._show_about)

        # 视图菜单
        # 视图菜单
        view_menu = menubar.addMenu("视图")
        view_action = QtGui.QAction("检测统计", self)
        view_action.triggered.connect(lambda: (
            self.stack.setCurrentIndex(2),
            self.stats_viewer.load_data()  # 切换到时自动加载数据
        ))
        view_menu.addAction(view_action)

    def _handle_export(self):
        """处理菜单中的导出操作"""
        try:
            if not hasattr(self, 'log_viewer'):  # 检查属性是否存在
                raise AttributeError("日志查看器未初始化")

            if self.stack.currentIndex() == 1:
                self.log_viewer._export_logs()
            else:
                QtWidgets.QMessageBox.information(
                    self,
                    "提示",
                    "请在日志查看页面执行导出操作"
                )

        except AttributeError as e:
            QtWidgets.QMessageBox.critical(
                self,
                "系统错误",
                f"无法执行导出操作: {str(e)}"
            )
        except Exception as e:
            QtWidgets.QMessageBox.critical(
                self,
                "错误",
                f"导出失败: {str(e)}"
            )

    def reset_detection(self):
        """重置检测结果"""
        if self.detection_status == "idle":
            # 重置计数器
            self.counter = ObjectCounter(self.detector.model.names)

            # 清空显示
            self.video_frame.clear_processed()

            # 更新日志
            self.update_log_signal.emit(f"[{time.strftime('%H:%M:%S')}] 检测结果已重置")

    def _setup_status_bar(self):
        """设置状态栏"""
        self.status_bar = QtWidgets.QStatusBar()
        self.setStatusBar(self.status_bar)

        # 状态指示灯
        self.status_indicator = QtWidgets.QLabel()
        self.status_indicator.setPixmap(
            QtGui.QPixmap(str(Config.ICONS_DIR / "gray_dot.png")).scaled(16, 16)
        )
        self.status_bar.addPermanentWidget(self.status_indicator)

        # 状态文本
        self.status_label = QtWidgets.QLabel("设备未连接")
        self.status_bar.addPermanentWidget(self.status_label)

        # FPS显示
        self.fps_label = QtWidgets.QLabel("FPS: 0.0")
        self.status_bar.addPermanentWidget(self.fps_label)

        # 初始消息
        self.status_bar.showMessage("系统就绪", 5000)

    def _setup_connections(self):
        """设置信号连接"""
        # 控制面板信号
        self.control_panel.cam_btn.clicked.connect(self._start_camera)
        self.control_panel.stop_btn.clicked.connect(self._stop)
        self.control_panel.video_btn.clicked.connect(self._open_video_file)

        # 自定义信号
        self.update_log_signal.connect(self.log_panel.append_log)
        self.update_frame_signal.connect(self.video_frame.update_original_frame)
        self.update_result_signal.connect(self.video_frame.update_processed_frame)

        # 日志信号
        self.logger.addHandler(self.log_panel.log_handler)

    def _setup_timers(self):
        """设置定时器"""
        self.timer_camera = QtCore.QTimer()
        self.timer_camera.timeout.connect(self._process_frame)

        self.timer_status = QtCore.QTimer()
        self.timer_status.timeout.connect(self._update_fps)
        self.timer_status.start(1000)  # 每秒更新一次FPS

    def _start_camera(self):
        """启动摄像头"""
        self.device_status = "connecting"
        self._update_status()
        self.control_panel.set_buttons_state(camera=False, video=False)

        self.update_log_signal.emit("正在连接DepthAI设备...")

        try:
            self.camera.connect()
            self.update_log_signal.emit(f"已连接设备: {self.camera.device_name}")
            self.update_log_signal.emit(f"USB速度: {self.camera.usb_speed}")

            self.device_status = "connected"
            self.control_panel.set_buttons_state(stop=True)

            if not self.timer_camera.isActive():
                self.timer_camera.start(25)  # 20 FPS

        except Exception as e:
            self.device_status = "error"
            self.update_log_signal.emit(f"连接失败: {str(e)}")
            self.control_panel.set_buttons_state(camera=True, video=True)

        finally:
            self._update_status()

    def _open_video_file(self):
        """打开视频文件"""
        file_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv);;所有文件 (*)"
        )

        if not file_path:
            return

        self._stop()  # 停止当前设备

        self.device_status = "processing_video"
        self._update_status()
        self.update_log_signal.emit(f"开始处理视频文件: {file_path}")

        try:
            fps = self.video_processor.open(file_path)
            self.update_log_signal.emit(f"视频信息: {fps:.2f} FPS")

            self.control_panel.set_buttons_state(camera=False, video=False, stop=True)
            self.timer_camera.start(1000 / fps)  # 按视频原始FPS处理

        except Exception as e:
            self.update_log_signal.emit(f"无法打开视频文件: {str(e)}")
            self.device_status = "error"
            self._update_status()
            self.control_panel.set_buttons_state(camera=True, video=True)

    def _process_frame(self):
        """处理当前帧"""
        try:
            frame = self._get_current_frame()

            if frame is None:
                return

            frame = cv2.resize(frame, (640, 640))

            # 更新原始帧显示
            self.update_frame_signal.emit(frame)

            # 更新帧计数器
            self.frame_counter += 1

            # 添加到检测队列
            self.detector.add_frame_to_queue(frame)

            # 尝试处理队列中的帧
            results = self.detector.process_queue()
            if results is not None:
                # 更新计数器
                counts = self.counter.update(results)
                if counts:
                    self._log_counts(counts)

                # 显示处理结果
                img = results.plot(line_width=1)
                self.update_result_signal.emit(img)

        except Exception as e:
            self.update_log_signal.emit(f"处理帧时出错: {str(e)}")
            if self.video_processor.is_open():
                self.update_log_signal.emit("尝试重新定位视频帧...")
                self.video_processor.reset()

    def _get_current_frame(self):
        """获取当前帧（来自摄像头或视频）"""
        if self.camera.is_connected():
            frame = self.camera.get_frame()
            if frame is not None:
                return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        elif self.video_processor.is_open():
            frame = self.video_processor.read_frame()
            if frame is not None:
                if len(frame.shape) == 3:
                    if frame.shape[2] == 4:
                        return cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
                    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                return cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
            else:
                self.update_log_signal.emit("视频播放完成")
                self._stop()

        return None

    def _log_counts(self, counts):
        """记录计数结果"""
        timestamp = time.strftime("%H:%M:%S")
        count_info = " | ".join([f"{k}:{v}" for k, v in counts.items()])
        self.update_log_signal.emit(f"[{timestamp}] 检测到: {count_info}")

    def show_final_results(self, summary):
        """
        记录并显示最终结果
        :param summary: 从counter.get_summary()获取的统计字典
        """
        if not summary:
            return

        # 准备记录数据
        final_results = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "counts": summary,
            "total": sum(summary.values())  # 计算总数
        }

        # 记录到文件
        log_path = self.data_logger.log_final_results(final_results)
        self.update_log_signal.emit(f"最终结果已保存至: {log_path}")

    def _stop(self):
        """停止所有处理"""
        self.timer_camera.stop()

        # 释放资源
        self.camera.disconnect()
        self.video_processor.close()

        # 显示最终统计
        summary = self.counter.get_summary()
        if summary:
            timestamp = time.strftime("%H:%M:%S")
            log_msg = f"[{timestamp}] 最终统计:\n"
            for cls, count in summary.items():
                log_msg += f"    {cls}: {count}\n"
            self.update_log_signal.emit(log_msg)
            self.show_final_results(summary)


        # 重置状态
        self.device_status = "disconnected"
        self.detection_status = "idle"
        self.control_panel.set_buttons_state(camera=True, video=True, stop=False)
        self.counter.reset()

        # 清除显示
        self.video_frame.clear()
        self._update_status()

    def _update_status(self):
        """更新状态显示"""
        # 设备状态
        status_info = {
            "processing_video": (str(Config.ICONS_DIR)+"/yellow_dot.png", "正在处理视频文件"),
            "connected": (str(Config.ICONS_DIR)+"/green_dot.png","设备已连接"),
            "error": (str(Config.ICONS_DIR)+"/red_dot.png", "错误"),
            "connecting": (str(Config.ICONS_DIR)+"/yellow_dot.png", "连接中..."),
            "disconnected": (str(Config.ICONS_DIR)+"/gray_dot.png", "就绪"),
            "processing": (str(Config.ICONS_DIR)+"/yellow_dot.png","正在检测目标...")
            }
        icon, text = status_info.get(self.device_status, (str(Config.ICONS_DIR)+"/gray_dot.png", "未知状态"))
        self.status_indicator.setPixmap(
            QtGui.QPixmap(str(Config.ICONS_DIR / icon)).scaled(16, 16)
        )
        self.status_label.setText(text)

        # 只在空闲状态启用重置按钮
        reset_enabled = (self.detection_status == "idle")

        self.control_panel.set_buttons_state(
            camera=(self.device_status == "disconnected"),
            video=(self.device_status == "disconnected"),
            stop=(self.device_status != "disconnected"),
            reset=reset_enabled  # 正确传递参数
        )

        # 处理状态
        if self.detection_status == "processing":
            self.status_bar.showMessage("正在检测目标...")
        else:
            self.status_bar.showMessage("就绪")

    def _update_fps(self):
        """更新FPS显示"""
        current_time = time.time()
        elapsed = current_time - self.last_time
        self.fps = self.frame_counter / elapsed if elapsed > 0 else 0
        self.fps_label.setText(f"FPS: {self.fps:.1f}")
        self.frame_counter = 0
        self.last_time = current_time

    def _show_about(self):
        """显示关于对话框"""
        about_text = """
        <b>DepthAI-YOLO 检测系统</b><br><br>
        版本: 1.0.0<br>
        开发团队: QJF-SAL<br>
        版权所有 © 2025<br><br>
        """

        QtWidgets.QMessageBox.about(
            self,
            "关于",
            about_text
        )
