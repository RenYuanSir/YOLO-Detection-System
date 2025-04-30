# DepthAI-YOLO 目标检测系统

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.4+-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.5+-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

基于 DepthAI 摄像头和 YOLO 算法的实时目标检测系统，包含数据统计可视化功能。

## 功能特性

- 🎥 **多源输入支持**
  - DepthAI 摄像头实时检测
  - 本地视频文件分析
- 📊 **智能统计功能**
  - 按类别自动计数
  - 进出方向判断
- 📈 **数据可视化**
  - 实时检测结果显示
  - 历史数据统计图表
- 🖥️ **专业界面**
  - 多页面管理系统
  - 自适应布局

## 技术栈

| 组件               | 技术选型                  |
|--------------------|--------------------------|
| 前端框架           | PySide6 (Qt for Python)  |
| 目标检测           | Ultralytics YOLOv5       |
| 3D感知            | Luxonis DepthAI          |
| 数据可视化         | Matplotlib               |
| 日志管理           | Python logging           |

## 安装指南

### 前置要求
- Python 3.8+
- DepthAI 兼容设备（如 OAK-D 摄像头）

### 安装步骤
1. 克隆仓库：
   ```bash
   git clone https://github.com/yourusername/depthai-yolo-detection.git
   cd depthai-yolo-detection
2. 创建虚拟环境
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate    # Windows
3. 安装依赖
   ```bash
   pip install -r requirements.txt


## 项目结构

    depthai-yolo-detection/
    ├── assets/               # 静态资源
    │   ├── icons/            # 应用图标
    │   └── models/           # 预训练模型
    ├── core/                 # 核心逻辑
    │   ├── camera.py         # 摄像头接口
    │   ├── detector.py       # YOLO 检测实现
    │   └── counter.py        # 目标计数器
    ├── ui/                   # 用户界面
    │   ├── components/       # 可复用组件
    │   └── styles.py         # 样式定义
    ├── utils/                # 工具模块
    │   ├── logger.py         # 日志系统
    │   └── helpers.py        # 辅助函数
    ├── main.py               # 应用入口
    ├── requirements.txt      # 依赖清单
    └── README.md             # 项目文档

## 配置说明
   在 config.py 中可修改以下参数：
```python
   class Config:
       # 模型路径
       MODEL_PATH = "models/best.pt"
      
       # 界面设置
       WINDOW_SIZE = (1280, 720)
      
       # 日志配置
       LOG_DIR = "logs"
       MAX_LOG_FILES = 30
```

## 常见问题
### Q1: 如何连接 DepthAI 设备？
- 确保设备通过 USB3.0 接口连接，并安装最新固件：
    ```bash
    python -m depthai_installer

### Q2: 检测结果不准确？
尝试：
  
   - 更新模型文件
   - 调整摄像头位置
   - 检查环境光照条件
## 贡献指南
   欢迎提交 Issue 或 PR，请遵循以下流程：

   - Fork 本项目
   - 创建特性分支 (git checkout -b feature/your-feature)
   - 提交更改 (git commit -am 'Add some feature')
   - 推送分支 (git push origin feature/your-feature)
   - 新建 Pull Request

