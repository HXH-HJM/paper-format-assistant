# 论文格式助手 - 生产环境 Dockerfile
# 同时构建前端和后端，无需提前 build

# ── 前端构建阶段 ──────────────────────────────────────
FROM node:22-alpine AS frontend-builder

WORKDIR /app/frontend

# 复制前端源码
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --legacy-peer-deps

COPY frontend/ ./
ENV VITE_API_URL=/api
RUN npm run build

# ── 后端运行阶段 ──────────────────────────────────────
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端代码
COPY app/ ./app/

# 从前端构建阶段复制 dist
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist/

# Railway 需要设置 PORT 环境变量
ENV PORT=8000
ENV HOST=0.0.0.0
ENV PYTHONUNBUFFERED=1

# 创建存储目录
RUN mkdir -p uploads outputs

# 暴露端口
EXPOSE ${PORT}

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
