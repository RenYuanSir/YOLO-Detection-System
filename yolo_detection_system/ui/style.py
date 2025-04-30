def app_style():
    """返回现代化应用程序样式表"""
    return """
        /* 基础色调 */
        * {
            color: #e0e0e0;
            selection-background-color: #3daee9;
        }

        QMainWindow {
            background-color: #1e1e1e;
            font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif;
        }

        /* 卡片式面板 */
        QGroupBox {
            font: bold 14px;
            border: 1px solid #383838;
            border-radius: 8px;
            margin-top: 15px;
            padding-top: 25px;
            background-color: #2d2d2d;
            color: #ffffff;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px;
            color: #3daee9;
        }

        /* 现代化按钮 */
        QPushButton {
            background-color: #6ea9b5;
            border: none;
            color: white;
            padding: 8px 20px;  /* 调整上下padding */
            font-size: 14px;
            min-height: 36px;   /* 设置最小高度 */
            border-radius: 4px;
            min-width: 120px;
            margin: 4px 2px;
        }

        /* 确保按钮文本垂直居中 */
        QPushButton::menu-button {
            padding: 8px;
        }

        /* 图标按钮的特殊处理 */
        QPushButton[iconOnly=true] {
            padding: 8px;  /* 纯图标按钮的padding */
        }

        /* 确保带图标的按钮文本对齐 */
        QPushButton QLabel {
            padding: 0;
            margin: 0;
            line-height: 1.2;  /* 行高设置 */
        }

        QPushButton:hover {
            background-color: #2a92c7;
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }

        QPushButton:pressed {
            background-color: #1a7aad;
            transform: translateY(1px);
        }

        QPushButton:disabled {
            background-color: #5a5a5a;
            color: #999999;
        }
        
        /* 重置按钮特殊样式 */
        QPushButton#resetButton {
            background-color: #f39c12;
        }
        QPushButton#resetButton:hover {
            background-color: #e67e22;
        }
        QPushButton#resetButton:pressed {
            background-color: #d35400;
        }
        QPushButton#resetButton:disabled {
            background-color: #7f8c8d;
        }

        /* 高级文本框 */
        QTextBrowser {
            background-color: #252525;
            border: 1px solid #383838;
            border-radius: 6px;
            padding: 10px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 13px;
            color: #e0e0e0;
            selection-background-color: #3daee9;
            selection-color: white;
        }

        /* 标签增强 */
        QLabel {
            qproperty-alignment: AlignCenter;
            font-size: 14px;
        }

        /* 视频显示标签特殊样式 */
        QLabel#videoLabel {
            border: 2px solid #383838;
            border-radius: 4px;
            background: #000000;
        }

        /* 状态栏美化 */
        QStatusBar {
            background-color: #252525;
            border-top: 1px solid #383838;
            padding: 4px;
        }

        /* 滚动条样式 */
        QScrollBar:vertical {
            border: none;
            background: #252525;
            width: 10px;
            margin: 0px 0px 0px 0px;
        }

        QScrollBar::handle:vertical {
            background: #4a4a4a;
            min-height: 20px;
            border-radius: 5px;
        }

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            background: none;
        }

        /* 进度条样式 */
        QProgressBar {
            border: 1px solid #383838;
            border-radius: 3px;
            text-align: center;
            background: #252525;
        }

        QProgressBar::chunk {
            background-color: #3daee9;
            width: 10px;
        }

        /* 工具提示 */
        QToolTip {
            background-color: #3a3a3a;
            color: white;
            border: 1px solid #5a5a5a;
            border-radius: 3px;
            padding: 5px;
        }
        /* 主窗口样式 */
        QMainWindow {
            background-color: #2d2d2d;
            font-family: 'Microsoft YaHei';
        }
        
        /* 菜单栏样式 */
        QMenuBar {
            background-color: #3d3d3d;
            padding: 5px;
        }
        QMenuBar::item {
            padding: 5px 10px;
            color: #ffffff;
        }
        QMenuBar::item:selected {
            background-color: #2a92c7;
        }
        
        /* 日志表格样式 */
        QTableWidget {
            font-family: 'Microsoft YaHei';
            font-size: 12px;
            background-color: #252525;
            gridline-color: #383838;
        }
        
        QTableWidget::item {
            padding: 8px;
            border: none;
            color: #e0e0e0;
        }
        
        QHeaderView::section {
            background-color: #3d3d3d;
            color: white;
            padding: 8px;
            border: none;
        }
        
        /* 图表容器样式 */
        QWidget#ChartContainer {
            border: 1px solid #383838;
            border-radius: 5px;
            padding: 5px;
            background: #2d2d2d;
        }
        
        /* 滚动条样式 */
        QScrollBar:vertical {
            width: 10px;
            background: #2d2d2d;
        }
    """

