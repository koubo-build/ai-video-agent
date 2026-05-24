# ============================================
# 短视频AI智能体 - 后端 Dockerfile
# 基于 Python 3.11-slim 镜像，安装必要系统依赖
# ============================================

# 使用官方 Python 3.11 精简镜像
FROM python:3.11-slim AS base

# 设置环境变量：Python 不缓冲输出，便于日志实时查看
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 设置工作目录
WORKDIR /app

# 安装系统依赖
# - ffmpeg: 音视频处理核心依赖
# - portaudio19-dev: 音频录制库开发头文件
# - build-essential: C/C++ 编译工具链（部分 Python 包需要编译）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ffmpeg \
        portaudio19-dev \
        build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 先复制 requirements.txt 并安装 Python 依赖
# 利用 Docker 缓存层：依赖不变时无需重新安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY app/ ./app/
COPY migrations/ ./migrations/

# 暴露 FastAPI 服务端口
EXPOSE 8000

# 使用 uvicorn 启动 ASGI 服务
# --host 0.0.0.0 监听所有网络接口，容器内必须
# --port 8000 对应 EXPOSE 端口
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
