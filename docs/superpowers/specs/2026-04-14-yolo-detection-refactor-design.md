# YOLO 目标检测系统工程化重构设计文档

**日期**: 2026-04-14
**目标环境**: NVIDIA Jetson Orin, Ubuntu 22.04.5 LTS, Python 3.11.0, torch-2.9.0+cu126, Ultralytics 8.3.63

---

## 1. 目标与范围

### 1.1 目标
对现有基于 PySide6 + Ultralytics YOLO + DepthAI 的桌面目标检测应用进行全面的工程化重构、性能优化、前端优化，最终通过 Docker 容器化部署。核心诉求是：
- **移除 Qt 依赖**，改为 Web 化访问（FastAPI + 前端页面）
- **解决主线程阻塞问题**，实现采集与推理的异步解耦
- **提升 Jetson Orin 上的推理性能**（CUDA FP16、TensorRT 预留）
- **补齐工程化能力**（类型注解、配置分层、结构化日志、异常边界处理）
- **提供完整的 Docker 容器化方案**，适配目标 CUDA 环境

### 1.2 范围
- 后端：从 PySide6 迁移到 FastAPI，保留并优化核心检测/计数/视频采集逻辑
- 前端：构建轻量 Web 前端（纯 HTML/JS + Vue 3 CDN），替代 Qt 界面
- 部署：提供 Dockerfile 与 docker-compose.yml，支持 NVIDIA Container Toolkit

---

## 2. 架构设计

### 2.1 整体架构
采用 **FastAPI 后端 + 现代 Web 前端 + Docker** 的单体架构：

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser (Client)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Video Feed  │  │  Control UI  │  │  Stats & Charts  │  │
│  │  <img> MJPEG │  │  Start/Stop  │  │  ECharts/Chart.js│  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                             │ HTTP
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                      │
│  ┌─────────────┐  ┌─────────────┐  ┌────────────────────┐  │
│  │  Detection  │  │   Stream    │  │       Stats        │  │
│  │   Router    │  │   Router    │  │      Router        │  │
│  └─────────────┘  └─────────────┘  └────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              StreamManager (Singleton)               │  │
│  │         Thread-safe state & queue management         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                             │ Threading + Queue
┌─────────────────────────────────────────────────────────────┐
│                  Video Processing Pipeline                  │
│  ┌────────────────┐         raw_queue          ┌──────────┐ │
│  │ Capture Thread │  ───────────────────────►  │ Infer    │ │
│  │ (DepthAI/Video)│   maxsize=2, drop oldest  │ Thread   │ │
│  └────────────────┘                           └──────────┘ │
│                                                      │       │
│                                              result_queue    │
│                                              maxsize=1       │
│                                                      │       │
│                                               ┌──────────┐   │
│                                               │ MJPEG    │   │
│                                               │ Stream   │   │
│                                               └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 目录结构

```
yolo_detection_system/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口，挂载静态文件
│   ├── api/
│   │   ├── router.py           # API 路由聚合
│   │   └── v1/
│   │       ├── detection.py    # 检测控制接口
│   │       ├── stream.py       # MJPEG 视频流
│   │       └── stats.py        # 统计数据接口
│   ├── core/
│   │   ├── detector.py         # YOLO 推理引擎（异步线程安全包装）
│   │   ├── camera.py           # DepthAI 摄像头封装
│   │   ├── video.py            # 本地视频文件采集
│   │   ├── counter.py          # 目标计数逻辑（复用并修复现有算法）
│   │   └── pipeline.py         # 视频处理管线（生产者-消费者模型）
│   ├── schemas/
│   │   └── detection.py        # Pydantic 请求/响应模型
│   ├── config.py               # Pydantic-Settings 配置
│   ├── services/
│   │   └── stream_manager.py   # 全局流管理器（单例）
│   └── utils/
│       └── logger.py           # 结构化日志（loguru）
├── web/                        # 前端资源
│   ├── index.html
│   └── static/
│       ├── css/
│       ├── js/
│       └── assets/
├── models/                     # 模型文件挂载卷（best.pt 等）
├── logs/                       # 检测日志持久化
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 3. 核心组件设计

### 3.1 视频处理管线（`core/pipeline.py`）

**生产者-消费者模型**
- **采集线程** (`CaptureThread`): 持续从 DepthAI 设备或本地视频文件读取帧，放入 `raw_queue`。
- **推理线程** (`InferenceThread`): 从 `raw_queue` 取帧，调用 `ObjectDetector.detect()`，更新 `ObjectCounter`，将绘制后的结果帧放入 `result_queue`。
- **停止机制**: 使用 `threading.Event` (`stop_event`) 实现优雅退出，确保资源释放。

**队列策略（双缓冲 + 丢帧）**
- `raw_queue`: `maxsize=2`。若采集速度超过推理速度，丢弃旧帧，保证推理始终处理最新画面。
- `result_queue`: `maxsize=1`。MJPEG 流消费速度可能慢于推理，只保留最新绘制帧，降低内存占用。

### 3.2 全局流管理器（`services/stream_manager.py`）

单例模式，维护以下状态（使用 `threading.Lock` 保护）：
- `running: bool` — 是否正在运行
- `source: str | None` — 当前输入源
- `fps: float` — 实时 FPS
- `device_name: str | None` — DepthAI 设备名
- `usb_speed: str | None` — USB 连接速度
- `current_counts: dict[str, int]` — 当前计数结果

提供方法：
- `start(source: str)` — 启动管线
- `stop()` — 停止管线并释放资源
- `reset_counter()` — 重置计数器
- `get_frame_generator()` — 生成 MJPEG 帧流（供 `StreamingResponse` 消费）

### 3.3 YOLO 推理引擎（`core/detector.py`）

- 加载模型时强制指定 `device="cuda:0"`（如果可用）。
- 推理参数：
  - `imgsz=640`
  - `half=True`（FP16，显著提升 Orin 吞吐量）
  - `verbose=False`
  - `persist=True`（跟踪启用）
- **TensorRT 预留**: 配置项 `USE_TENSORRT`（默认 `False`）。若开启且 `.engine` 文件不存在，首次启动时自动调用 `model.export(format="engine", half=True)`。

### 3.4 计数器（`core/counter.py`）

基于现有 `ObjectCounter` 修复并优化：
- 保留跟踪 ID 计数和简单计数两种降级策略。
- 修复 `reset()` 方法中引用 `self.classwise_counts` 的错误（应引用 `self.counter.classwise_counts`）。
- 增加线程安全锁，保证在多线程推理时状态一致。

---

## 4. API 设计

### 4.1 路由列表

| 方法 | 路径 | 功能 |
|------|------|------|
| `POST` | `/api/v1/detection/start` | 启动检测 |
| `POST` | `/api/v1/detection/stop` | 停止检测 |
| `POST` | `/api/v1/detection/reset` | 重置计数器 |
| `GET` | `/api/v1/detection/status` | 获取当前运行状态 |
| `GET` | `/api/v1/stream/video_feed` | MJPEG 实时视频流 |
| `GET` | `/api/v1/stats/current` | 当前会话实时计数 |
| `GET` | `/api/v1/stats/history` | 查询历史检测记录 |
| `GET` | `/health` | 系统健康检查 |

### 4.2 Pydantic 模型

```python
class StartRequest(BaseModel):
    source: str  # "depthai" 或 "/path/to/video.mp4"

class DetectionStatus(BaseModel):
    running: bool
    source: str | None
    fps: float
    device_name: str | None
    usb_speed: str | None

class CurrentStats(BaseModel):
    counts: dict[str, int]
    total: int
    timestamp: str

class HealthCheck(BaseModel):
    status: str
    cuda_available: bool
    model_loaded: bool
```

---

## 5. 前端设计

### 5.1 技术选型
- **Vue 3**（通过 CDN 引入，无需构建工具）
- **ECharts**（实时统计图表）
- **原生 CSS Grid + Flexbox**（响应式布局）
- **暗色主题**

### 5.2 页面布局
- **顶部导航栏**：系统标题、状态指示灯（绿/黄/红）、FPS 显示。
- **左侧视频区（60%）**：`<img src="/api/v1/stream/video_feed">` 实时拉取 MJPEG 流。
- **右侧控制区（40%）**：
  - 源选择：DepthAI / 上传本地视频
  - 操作按钮：开始、停止、重置
  - 实时统计：分类计数列表 + ECharts 环形图
- **底部日志区**：检测事件滚动列表（通过轮询 `/api/v1/stats/current` 更新）。

---

## 6. 性能优化策略

### 6.1 异步与多线程解耦
- FastAPI 主线程运行在 asyncio 事件循环，所有 HTTP I/O 非阻塞。
- 采集和推理在独立 `threading.Thread` 中执行，通过 Queue 与主线程通信。

### 6.2 帧队列策略
- `raw_queue.maxsize = 2`，`put(block=False)` 丢弃堆积的旧帧。
- `result_queue.maxsize = 1`，始终只保留最新绘制帧。

### 6.3 CUDA/Orin 专项优化
- 自动检测 CUDA 可用性，模型默认加载到 `cuda:0`。
- 开启 FP16 (`half=True`) 推理。
- 预留 TensorRT 自动导出路径。
- OpenCV 尝试启用硬件加速解码。

### 6.4 内存与资源控制
- 队列大小上限防止帧堆积导致内存暴涨。
- `try/finally` 确保 DepthAI 设备和视频句柄总是被释放。
- 日志启用按天轮转，保留 7 天。

---

## 7. Docker 容器化方案

### 7.1 Dockerfile 策略

基础镜像选择原则（适配 Jetson Orin ARM64 + CUDA 12.6）：
- 优先使用 `nvcr.io/nvidia/pytorch:25.02-py3-igpu` 或匹配 `torch-2.9.0+cu126` 的镜像。
- 若官方镜像不可用，基于 `ubuntu:22.04` 手动安装 CUDA runtime + Python 3.11。

构建步骤：
1. 安装系统依赖：`libglib2.0-0`, `libsm6`, `libxext6`, `libgomp1`, `libusb-1.0-0`
2. 安装 Python 依赖：`fastapi`, `uvicorn[standard]`, `opencv-python-headless`, `ultralytics==8.3.63`, `depthai`, `loguru`, `pydantic-settings`, `python-multipart`
3. 复制应用代码和前端静态资源
4. 暴露端口 `8000`
5. 启动：`uvicorn app.main:app --host 0.0.0.0 --port 8000`

### 7.2 docker-compose.yml

```yaml
services:
  yolo-detection:
    build: .
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - CUDA_VISIBLE_DEVICES=0
    volumes:
      - ./models:/app/models:ro
      - ./logs:/app/logs
      - /dev/bus/usb:/dev/bus/usb
    ports:
      - "8000:8000"
    privileged: true
```

---

## 8. 错误处理与可观测性

### 8.1 全局异常处理
- FastAPI 自定义 `HTTPException` 处理器，统一返回 JSON 错误体：`{ "detail": "...", "type": "..." }`。

### 8.2 关键错误场景
- **模型未找到**：启动时检查 `MODEL_PATH`，若不存在则健康检查返回 `healthy=false`，日志输出明确错误。
- **DepthAI 连接失败**：`POST /detection/start` 返回 HTTP 503，前端提示“设备未找到”。
- **视频文件无法打开**：返回 HTTP 400，附带文件路径和底层异常信息。
- **队列溢出**：通过 `put(block=False)` + 丢弃策略防止内存无限增长。

### 8.3 日志与监控
- 使用 `loguru` 输出带时间戳、级别、模块名的结构化日志。
- 日志文件按天轮转（`logs/app.{YYYY-MM-DD}.log`），保留 7 天。
- `/health` 返回 CUDA 状态、模型加载状态，便于远程诊断。

---

## 9. 依赖清单

```
fastapi>=0.115.0
uvicorn[standard]>=0.32.0
python-multipart>=0.0.12
pydantic>=2.9.0
pydantic-settings>=2.6.0
ultralytics==8.3.63
opencv-python-headless>=4.10.0
loguru>=0.7.0
numpy>=1.26.0
depthai>=2.30.0
```

---

## 10. 验收标准

- [ ] 后端成功迁移到 FastAPI，Qt/PySide6 代码完全移除
- [ ] 视频采集与 YOLO 推理运行在不同线程，API 响应不卡顿
- [ ] `/stream/video_feed` 能在浏览器中稳定播放 MJPEG 实时流
- [ ] 前端页面具备开始/停止/重置控制、实时统计图表、日志展示
- [ ] Jetson Orin 上模型成功加载到 `cuda:0`，FP16 推理正常
- [ ] `docker-compose up` 能一键启动服务，容器内可访问 DepthAI 摄像头
- [ ] `/health` 返回正常，全局异常处理覆盖所有边界场景
