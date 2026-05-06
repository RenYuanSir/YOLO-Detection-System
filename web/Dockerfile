# ============================================
# AI目标检测系统 - 前端Dockerfile
# 针对边缘工控机优化的轻量级镜像
# ============================================

# 构建阶段
FROM node:20-alpine AS builder

WORKDIR /app

# 复制依赖文件
COPY package*.json ./

# 安装依赖（包含构建所需的 devDependencies）
RUN npm ci && npm cache clean --force

# 复制源码
COPY . .

# 构建应用
RUN npm run build

# ============================================
# 生产阶段 - 使用Nginx Alpine
# ============================================
FROM nginx:alpine

# 安装必要的工具
RUN apk add --no-cache curl ca-certificates && \
    rm -rf /var/cache/apk/*

# 复制Nginx配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html/static

# 创建入口HTML
RUN echo '<!DOCTYPE html>\
<html>\
<head>\
<meta http-equiv="refresh" content="0;url=/static/">\
</head>\
<body>Loading...</body>\
</html>' > /usr/share/nginx/html/index.html

# 健康检查
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:80/static/ || exit 1

# 暴露端口
EXPOSE 80

# 启动Nginx
CMD ["nginx", "-g", "daemon off;"]
