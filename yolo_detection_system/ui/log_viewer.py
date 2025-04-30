import csv
import json
from pathlib import Path
from PySide6 import QtWidgets, QtCore


class LogViewerPage(QtWidgets.QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.log_table = QtWidgets.QTableWidget()
        self.parent = parent
        self._setup_ui()

    def _setup_ui(self):
        layout = QtWidgets.QVBoxLayout()

        # 日期选择控件
        self.date_edit = QtWidgets.QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QtCore.QDate.currentDate())
        self.date_edit.dateChanged.connect(self._load_log)

        # 设置表格属性
        self.log_table.setColumnCount(3)
        self.log_table.setHorizontalHeaderLabels(["检测时间", "类别统计", "总计"])

        # 列宽策略
        self.log_table.horizontalHeader().setSectionResizeMode(
            0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents  # 时间列自适应宽度
        )
        self.log_table.horizontalHeader().setSectionResizeMode(
            1, QtWidgets.QHeaderView.ResizeMode.Stretch  # 统计列弹性伸缩
        )
        self.log_table.horizontalHeader().setSectionResizeMode(
            2, QtWidgets.QHeaderView.ResizeMode.ResizeToContents  # 总计列自适应
        )

        # 行高自适应+自动换行
        self.log_table.verticalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.ResizeToContents
        )
        self.log_table.setWordWrap(True)
        self.log_table.setTextElideMode(QtCore.Qt.TextElideMode.ElideNone)  # 禁用省略号

        # 设置表头伸缩模式
        header = self.log_table.horizontalHeader()
        header.setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)

        # 刷新按钮
        refresh_btn = QtWidgets.QPushButton("刷新")
        refresh_btn.clicked.connect(self._load_log)

        # 布局设置
        top_layout = QtWidgets.QHBoxLayout()
        top_layout.addWidget(QtWidgets.QLabel("选择日期:"))
        top_layout.addWidget(self.date_edit)
        top_layout.addWidget(refresh_btn)
        top_layout.addStretch()

        layout.addLayout(top_layout)
        layout.addWidget(self.log_table)
        self.setLayout(layout)

        # 初始加载
        self._load_log()

    def _load_log(self):
        """加载并格式化日志数据（适配新JSON格式）"""
        date = self.date_edit.date().toString("yyyy-MM-dd")
        log_file = Path("detection_logs") / f"{date}.json"

        self.log_table.setRowCount(0)

        if not log_file.exists():
            return

        with open(log_file) as f:
            logs = json.load(f)

            for row, log in enumerate(logs):
                self.log_table.insertRow(row)

                # 第一列：时间（居中显示）
                time_item = QtWidgets.QTableWidgetItem(log.get("timestamp", ""))
                time_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

                # 第二列：格式化"类别: 数量"（自动换行）
                counts_text = "\n".join([
                    f"{cls}: {count}"
                    for cls, count in log.get("counts", {}).items()
                ])
                counts_item = QtWidgets.QTableWidgetItem(counts_text)
                counts_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

                # 第三列：总数（居中显示）
                total_item = QtWidgets.QTableWidgetItem(str(log.get("total", 0)))
                total_item.setTextAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

                # 设置所有单元格为只读
                for item in [time_item, counts_item, total_item]:
                    item.setFlags(QtCore.Qt.ItemFlag.ItemIsEnabled)

                # 添加到表格
                self.log_table.setItem(row, 0, time_item)
                self.log_table.setItem(row, 1, counts_item)
                self.log_table.setItem(row, 2, total_item)

    def _export_logs(self):
        """导出当前显示的日志数据"""
        date = self.date_edit.date().toString("yyyy-MM-dd")
        log_file = Path("detection_logs") / f"{date}.json"

        if not log_file.exists():
            QtWidgets.QMessageBox.warning(self, "警告", f"未找到{date}的日志文件")
            return

        # 获取导出路径
        export_path, _ = QtWidgets.QFileDialog.getSaveFileName(
            self,
            "导出日志文件",
            f"检测日志_{date}",
            "JSON文件 (*.json);;CSV文件 (*.csv);;所有文件 (*)"
        )

        if not export_path:
            return

        try:
            # 读取原始日志数据
            with open(log_file) as f:
                logs = json.load(f)

            # 根据格式保存
            if export_path.endswith('.csv'):
                self._export_to_csv(logs, export_path)
            else:  # 默认JSON
                with open(export_path, 'w') as f:
                    json.dump(logs, f, indent=2)

            QtWidgets.QMessageBox.information(self, "成功", f"日志已导出到:\n{export_path}")

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")

    def _export_to_csv(self, logs, path):
        """将日志导出为CSV格式"""
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['时间戳', '检测类别', '数量', '总计'])

            for log in logs:
                timestamp = log.get('timestamp', '')
                total = log.get('total', 0)

                # 每个类别单独一行
                for cls, count in log.get('counts', {}).items():
                    writer.writerow([timestamp, cls, count, total])