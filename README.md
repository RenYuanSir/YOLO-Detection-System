# YOLO Detection System

基于 YOLO + FastAPI + Vue3 的实时目标检测系统，支持 DepthAI 摄像头和本地视频输入，提供 Web 可视化界面与数据管理功能。

## 功能特性

### 核心检测
- **实时视频流** — 支持 DepthAI OAK 摄像头或本地视频文件
- **目标检测与计数** — 基于 Ultralytics YOLO 模型，实时框选并分类统计
- **检测框叠加** — 视频流叠加检测框、追踪轨迹、计数线

### 扩展面板（4 个）
| 面板 | 功能 |
|------|------|
| **历史记录** | 按天查看检测趋势折线图 + 数据明细表，支持日期导航 |
| **报警设置** | CPU/内存/FPS 阈值配置，超限时触发浏览器通知 |
| **数据导出** | 选择日期范围，导出 CSV 或 JSON 格式的检测统计数据 |
| **模型配置** | 查看/修改模型路径、推理尺寸、CUDA 设备、FP16、TensorRT、置信度阈值、计数区域 |

### 系统监控
- 实时 FPS、推理耗时、CPU 使用率、内存使用率
- FPS 和推理耗时 sparkline 迷你图
- 系统日志面板

## 技术栈

| 层级 | 技术 |
|------|------|
| 检测引擎 | Python 3.11 + Ultralytics YOLO + DepthAI SDK |
| 后端 API | FastAPI + Uvicorn + Pydantic |
| 前端 UI | Vue 3.4 + Vite 5 + Canvas（自绘图表） |
| 数据存储 | 每日 JSON 快照文件（`logs/{date}.json`） |
| 部署 | Docker / Docker Compose（可选） |

## 目录结构

```
.
├── app/                    # FastAPI 后端
│   ├── api/v1/            # API 路由（检测、统计、系统、流）
│   ├── core/              # 检测核心（camera, counter, detector, pipeline）
│   ├── schemas/           # Pydantic 数据模型
│   ├── services/          # StreamManager（单例流管理）
│   └── main.py            # FastAPI 入口
├── web/                    # Vue3 前端
│   ├── src/components/    # 面板组件
│   ├── src/composables/   # API 客户端、系统指标
│   └── vite.config.js     # Vite 配置（proxy /api → localhost:8000）
├── tests/                  # 后端集成测试
├── docs/                   # 设计文档与实现计划
├── models/                 # YOLO 模型文件（*.pt，不纳入 git）
├── logs/                   # 数据日志与报警配置（不纳入 git）
├── uploads/                # 上传的视频文件
├── requirements.txt        # Python 依赖
└── start.sh / start.bat    # 一键启动脚本
```

## 环境准备

### 1. 克隆仓库

```bash
git clone https://github.com/RenYuanSir/YOLO-Detection-System.git
cd YOLO-Detection-System
```

### 2. 创建 Conda 环境

```bash
conda create -n yolov12 python=3.11 -y
conda activate yolov12
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

> **注意**：Windows 用户若遇到 `libiomp5md.dll` 冲突，启动时加环境变量 `KMP_DUPLICATE_LIB_OK=TRUE`。

### 4. 放置模型文件

将 YOLO 模型文件（如 `best.pt`、`yolo11n.pt`）放入 `models/` 目录。首次运行若 `models/best.pt` 不存在，系统会使用默认配置提示。

### 5. 安装前端依赖（开发模式需要）

```bash
cd web
npm install
```

## 快速启动

### Linux / macOS（一键脚本）

```bash
chmod +x start.sh
./start.sh
```

脚本会同时启动：
- **后端**：`http://localhost:8000`
- **前端开发服务器**：`http://localhost:3000`

按 `Ctrl+C` 即可停止两个服务。

### Windows（一键脚本）

双击 `start.bat`，或在终端执行：

```cmd
start.bat
```

### 手动启动（分终端）

**终端 1 — 后端：**
```bash
conda activate yolov12
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**终端 2 — 前端：**
```bash
cd web
npx vite
```

## 使用说明

1. 打开浏览器访问 `http://localhost:3000`
2. 在**控制面板**选择视频源（DepthAI 摄像头或本地视频文件）
3. 点击**开始检测**启动视频流
4. 在右侧查看实时统计、系统指标和日志
5. 切换底部**扩展模块**标签页使用历史记录、报警、导出、模型配置功能

### 报警通知

首次触发资源报警时，浏览器会请求通知权限。授予后，当 CPU/内存/FPS 超出阈值时将在桌面弹出系统通知。

### 数据导出

- 选择开始/截止日期（支持跨天）
- 选择 CSV 或 JSON 格式
- 点击下载，文件自动保存到浏览器默认下载目录

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| POST | `/api/v1/detection/start` | 启动检测 |
| POST | `/api/v1/detection/stop` | 停止检测 |
| POST | `/api/v1/detection/reset` | 重置计数器 |
| GET | `/api/v1/detection/status` | 获取运行状态 |
| POST | `/api/v1/detection/upload` | 上传视频文件 |
| GET | `/api/v1/stats/current` | 当前检测统计 |
| GET | `/api/v1/stats/history?date=YYYY-MM-DD` | 按天查询历史记录 |
| GET | `/api/v1/stats/export?start=&end=&format=` | 导出统计数据 |
| GET | `/api/v1/system/metrics` | 系统资源指标 |
| GET/POST | `/api/v1/system/alarm/config` | 报警配置读写 |
| GET/PUT | `/api/v1/system/model/config` | 模型配置读写 |
| GET | `/api/v1/stream/video_feed` | MJPEG 视频流 |

## 配置项

后端配置位于 `app/config.py`，支持通过 `.env` 文件或环境变量覆盖：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MODEL_PATH` | `models/best.pt` | 模型文件路径 |
| `INFERENCE_SIZE` | `(640, 640)` | 推理输入尺寸 |
| `CUDA_DEVICE` | `cuda:0` | CUDA 设备 |
| `USE_FP16` | `True` | 半精度推理 |
| `USE_TENSORRT` | `False` | TensorRT 加速 |
| `COUNTING_REGION` | `None` | 计数区域坐标（自动居中） |

运行时可通过前端**模型配置**面板修改部分参数，其中推理配置（模型路径、推理尺寸、CUDA、FP16、TensorRT）需重启检测后生效，运行时参数（置信度阈值、计数区域）即时生效。

## 数据持久化

检测数据以 **快照格式** 保存到 `logs/{YYYY-MM-DD}.json`：

```json
[
  {"timestamp": "14:30:05", "counts": {"person": 15, "car": 7}},
  {"timestamp": "14:30:10", "counts": {"person": 18, "car": 9}}
]
```

每 5 秒自动写入一次，检测停止时强制 flush，防止数据丢失。

## 测试

```bash
conda activate yolov12
KMP_DUPLICATE_LIB_OK=TRUE python -m pytest tests/test_api.py -v
```

## Docker 部署（可选）

```bash
docker-compose up --build
```

访问 `http://localhost`（Nginx 反向代理到前端静态资源，API 通过 `/api` 路径代理）。

## 许可证

MIT License
