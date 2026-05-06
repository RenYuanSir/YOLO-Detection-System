# AI目标检测系统 - 前端

针对边缘工控机优化的现代化目标检测系统前端。

## 特性

- **高性能**: Vite构建，代码分割，资源优化
- **科技感UI**: 深色主题，青绿色系，简洁现代
- **实时数据**: FPS、推理时间、CPU/内存监控
- **可扩展**: 预留扩展模块插槽
- **边缘优化**: Docker部署，资源限制，健康检查

## 技术栈

- Vue 3 (Composition API)
- Vite 5
- 原生CSS变量
- 无UI框架依赖（轻量级）

## 开发

```bash
# 安装依赖
npm install

# 开发服务器
npm run dev

# 构建
npm run build

# 预览
npm run preview
```

## Docker部署

```bash
# 构建镜像
docker build -t detection-frontend .

# 运行容器
docker run -d -p 80:80 --name detection-frontend detection-frontend

# 或使用docker-compose
docker-compose up -d
```

## 边缘工控机优化

- 镜像大小: ~25MB (Alpine基础)
- 内存限制: 128MB
- CPU限制: 0.5核
- Gzip压缩启用
- 静态资源缓存1年

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/v1/detection/status | GET | 获取检测状态 |
| /api/v1/detection/start | POST | 开始检测 |
| /api/v1/detection/stop | POST | 停止检测 |
| /api/v1/detection/reset | POST | 重置计数 |
| /api/v1/stats/current | GET | 获取统计数据 |
| /api/v1/stream/video_feed | GET | 视频流 |
| /api/v1/system/metrics | GET | 系统指标 |

## 目录结构

```
├── src/
│   ├── components/      # Vue组件
│   ├── composables/     # 组合式函数
│   ├── styles/          # 全局样式
│   ├── App.vue          # 根组件
│   └── main.js          # 入口
├── Dockerfile           # Docker构建
├── nginx.conf           # Nginx配置
├── docker-compose.yml   # 编排配置
└── vite.config.js       # Vite配置
```

## 扩展开发

在 `ExtensionSlot.vue` 组件中添加新功能模块。
