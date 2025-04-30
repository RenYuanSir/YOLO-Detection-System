from PySide6 import QtWidgets, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import json
from pathlib import Path
from matplotlib import rcParams
import matplotlib.pyplot as plt
from typing import Dict, List

# 预设所有检测类别
ALL_CATEGORIES = [
    "Ripe bunch",
    "Unripe bunch",
    "fully ripe",
    "ripe",
    "turning",
    "green"
]


class StatsViewerPage(QtWidgets.QWidget):
    def __init__(self, parent):
        # 设置中文字体
        rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
        rcParams['axes.unicode_minus'] = False

        super().__init__(parent)
        self.parent = parent
        self.raw_data: List[Dict] = []
        self.is_detail_expanded = True
        self.current_charts_per_row = 3  # 默认每行3个图表

        # 性能优化设置
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet("""
            StatsViewerPage {
                background: #252525;
            }
        """)

        self._setup_ui()
        self._setup_loading_overlay()

    def _setup_ui(self):
        """初始化UI界面"""
        self.layout = QtWidgets.QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # 1. 控制面板
        self._setup_control_panel()

        # 2. 创建主滚动区域
        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)

        # 3. 创建中央内容容器
        self.central_widget = QtWidgets.QWidget()
        self.central_widget.setLayout(QtWidgets.QVBoxLayout())
        self.central_widget.layout().setSpacing(20)
        self.central_widget.layout().setContentsMargins(20, 10, 20, 20)

        # 4. 汇总图表区域
        self.summary_container = QtWidgets.QWidget()
        self.summary_container.setLayout(QtWidgets.QVBoxLayout())
        self.summary_fig = Figure(figsize=(8, 4), dpi=100)
        self.summary_canvas = FigureCanvas(self.summary_fig)
        self.summary_container.layout().addWidget(self.summary_canvas)
        self.central_widget.layout().addWidget(self.summary_container)

        # 5. 详细图表区域
        self.detail_scroll = QtWidgets.QScrollArea()
        self.detail_scroll.setWidgetResizable(True)
        self.detail_widget = QtWidgets.QWidget()
        self.detail_widget.setLayout(QtWidgets.QVBoxLayout())
        self.detail_widget.layout().setSpacing(20)
        self.detail_scroll.setWidget(self.detail_widget)
        self.central_widget.layout().addWidget(self.detail_scroll)

        self.scroll_area.setWidget(self.central_widget)
        self.layout.addWidget(self.scroll_area)

    def _setup_control_panel(self):
        """创建控制面板"""
        panel = QtWidgets.QWidget()
        panel.setStyleSheet("background: #2d2d2d; border-radius: 5px;")
        panel_layout = QtWidgets.QHBoxLayout(panel)
        panel_layout.setContentsMargins(15, 10, 15, 10)

        # 日期选择
        self.date_edit = QtWidgets.QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QtCore.QDate.currentDate())
        self.date_edit.dateChanged.connect(self.load_data)
        self.date_edit.setStyleSheet("""
            QDateEdit {
                padding: 5px;
                min-width: 120px;
            }
        """)

        # 折叠按钮
        self.toggle_btn = QtWidgets.QPushButton("隐藏详细数据")
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.setChecked(True)
        self.toggle_btn.toggled.connect(self.toggle_details)
        self.toggle_btn.setStyleSheet("""
            QPushButton {
                padding: 5px 15px;
                border-radius: 4px;
                background: #3d3d3d;
            }
            QPushButton:hover {
                background: #4d4d4d;
            }
            QPushButton:checked {
                background: #5a5a5a;
            }
        """)

        panel_layout.addWidget(QtWidgets.QLabel("选择日期:"))
        panel_layout.addWidget(self.date_edit)
        panel_layout.addStretch()
        panel_layout.addWidget(self.toggle_btn)

        self.layout.addWidget(panel)

    def _setup_loading_overlay(self):
        """设置加载中覆盖层"""
        self.loading_overlay = QtWidgets.QWidget(self)
        self.loading_overlay.hide()
        self.loading_overlay.setStyleSheet("background: rgba(0,0,0,0.7);")
        self.loading_overlay.setGeometry(0, 0, self.width(), self.height())

        overlay_layout = QtWidgets.QVBoxLayout(self.loading_overlay)
        overlay_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        self.loading_label = QtWidgets.QLabel("加载中...")
        self.loading_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
            }
        """)
        overlay_layout.addWidget(self.loading_label)

    def resizeEvent(self, event):
        """响应窗口大小变化"""
        super().resizeEvent(event)
        self.loading_overlay.setGeometry(0, 0, self.width(), self.height())

        # 响应式调整每行图表数量
        new_charts_per_row = max(1, self.width() // 400)
        if new_charts_per_row != self.current_charts_per_row:
            self.current_charts_per_row = new_charts_per_row
            if self.is_detail_expanded and self.raw_data:
                self._create_detail_charts()

    def toggle_details(self, checked: bool):
        """切换详细数据显示状态"""
        self.is_detail_expanded = checked
        self._update_layout()
        self.toggle_btn.setText("隐藏详细数据" if checked else "显示详细数据")

    def _update_layout(self):
        """更新界面布局"""
        # 清空详细图表
        while self.detail_widget.layout().count():
            item = self.detail_widget.layout().takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # 显示详细数据
        if self.is_detail_expanded and self.raw_data:
            self._create_detail_charts()

        # 更新汇总图表
        self._update_summary_chart()

    def _create_detail_charts(self):
        """创建详细图表网格"""
        grid_widget = QtWidgets.QWidget()
        grid_layout = QtWidgets.QGridLayout(grid_widget)
        grid_layout.setHorizontalSpacing(20)
        grid_layout.setVerticalSpacing(20)
        grid_layout.setContentsMargins(0, 0, 0, 0)

        chart_width = 350
        chart_height = 300

        for i, record in enumerate(self.raw_data):
            row = i // self.current_charts_per_row
            col = i % self.current_charts_per_row

            # 创建图表容器
            container = QtWidgets.QWidget()
            container.setFixedSize(chart_width, chart_height + 50)
            container.setStyleSheet("""
                background: #2d2d2d;
                border-radius: 5px;
            """)

            # 垂直布局
            layout = QtWidgets.QVBoxLayout(container)
            layout.setContentsMargins(5, 5, 5, 5)
            layout.setSpacing(5)

            # 创建图表
            fig = Figure(figsize=(4, 3), dpi=80)
            canvas = FigureCanvas(fig)
            canvas.setFixedSize(chart_width, chart_height)
            self._plot_single_record(fig.add_subplot(111), record, f"检测 {i + 1}")

            # 时间标签
            time_label = QtWidgets.QLabel(
                f"时间: {record['timestamp'].split()[1]} | 总数: {record['total']}"
            )
            time_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            time_label.setStyleSheet("""
                QLabel {
                    color: #e0e0e0;
                    font-size: 12px;
                    padding: 5px;
                }
            """)

            # 添加到容器
            layout.addWidget(canvas)
            layout.addWidget(time_label)

            # 添加到网格
            grid_layout.addWidget(container, row, col)

        # 添加到详情区域
        self.detail_widget.layout().addWidget(grid_widget)

    def _update_summary_chart(self):
        """更新汇总图表"""
        self.summary_fig.clear()

        if not self.raw_data:
            ax = self.summary_fig.add_subplot(111)
            ax.text(0.5, 0.5, '没有找到当日数据',
                    ha='center', va='center')
            ax.set_axis_off()
        else:
            ax = self.summary_fig.add_subplot(111)
            self._plot_summary(ax)

        self.summary_canvas.draw()

    def load_data(self):
        """加载指定日期的数据"""
        self._show_loading()
        QtCore.QTimer.singleShot(100, self._actually_load_data)

    def _actually_load_data(self):
        """实际数据加载逻辑"""
        try:
            date = self.date_edit.date().toString("yyyy-MM-dd")
            log_file = Path("detection_logs") / f"{date}.json"

            self.raw_data = []
            if log_file.exists():
                with open(log_file) as f:
                    self.raw_data = json.load(f)

            self._update_layout()
        finally:
            self._hide_loading()

    def _show_loading(self):
        """显示加载状态"""
        self.loading_overlay.raise_()
        self.loading_overlay.show()
        QtWidgets.QApplication.processEvents()

    def _hide_loading(self):
        """隐藏加载状态"""
        self.loading_overlay.hide()

    def _plot_single_record(self, ax, record: Dict, title: str):
        """绘制单条检测记录图表"""
        # 准备数据 (确保包含所有类别)
        counts = {cat: 0 for cat in ALL_CATEGORIES}
        counts.update(record["counts"])

        # 创建柱状图
        bars = ax.bar(ALL_CATEGORIES, [counts[cat] for cat in ALL_CATEGORIES], color='#4CAF50')

        # 设置图表属性
        ax.set_title(title, pad=10)
        ax.set_ylabel("数量")

        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{int(height)}',
                        ha='center', va='bottom',
                        fontsize=8)

        # 美化图表
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)

        # 旋转x轴标签
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

        # 调整布局
        plt.tight_layout()

    def _plot_summary(self, ax):
        """绘制汇总统计图表"""
        # 汇总所有数据
        total_counts = {cat: 0 for cat in ALL_CATEGORIES}
        grand_total = 0

        for record in self.raw_data:
            for cat in ALL_CATEGORIES:
                total_counts[cat] += record["counts"].get(cat, 0)
            grand_total += record["total"]

        # 创建柱状图
        bars = ax.bar(ALL_CATEGORIES, [total_counts[cat] for cat in ALL_CATEGORIES], color='#3daee9')

        # 设置图表属性
        date = self.date_edit.date().toString("yyyy-MM-dd")
        ax.set_title(f"{date} 检测汇总 (总计: {grand_total})", pad=20)
        ax.set_ylabel("数量")

        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{int(height)}',
                        ha='center', va='bottom',
                        fontsize=9)

        # 美化图表
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)

        # 旋转x轴标签
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

        # 调整布局
        plt.tight_layout()
