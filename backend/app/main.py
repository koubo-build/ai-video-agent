"""
FastAPI 应用入口
挂载所有路由，配置CORS、静态文件、生命周期事件
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger

from app.core.config import get_settings
from app.core.database import init_db

# 导入所有路由模块
from app.api.script import router as script_router
from app.api.voice import router as voice_router
from app.api.digital_human import router as digital_human_router
from app.api.video_edit import router as video_edit_router
from app.api.publish import router as publish_router
from app.api.monitor import router as monitor_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时：初始化数据库、创建必要目录
    关闭时：清理资源
    """
    settings = get_settings()

    # ===== 启动时执行 =====
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 正在启动...")

    # 创建必要的目录
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    os.makedirs(settings.MUSIC_DIR, exist_ok=True)

    # 初始化数据库
    init_db()

    logger.info(f"✅ {settings.APP_NAME} 启动完成！")
    logger.info(f"📋 API文档: http://{settings.HOST}:{settings.PORT}/docs")

    yield

    # ===== 关闭时执行 =====
    logger.info(f"👋 {settings.APP_NAME} 正在关闭...")


# 创建FastAPI应用实例
app = FastAPI(
    title="短视频AI智能体",
    description=(
        "短视频AI智能体后端API服务\n\n"
        "## 功能模块\n"
        "- **文案模块**：文案提取、AI改写、标题生成\n"
        "- **声音模块**：声音克隆、语音合成\n"
        "- **数字人模块**：数字人视频生成\n"
        "- **视频混剪模块**：视频合成、素材搜索\n"
        "- **发布模块**：封面生成、多平台发布\n"
        "- **监控台**：模型状态监控、日志查看\n"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ===== 配置CORS中间件（允许前端跨域访问）=====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== 挂载所有API路由 =====
app.include_router(script_router)
app.include_router(voice_router)
app.include_router(digital_human_router)
app.include_router(video_edit_router)
app.include_router(publish_router)
app.include_router(monitor_router)

# ===== 挂载静态文件目录（用于访问生成的视频、音频、封面等文件）=====
settings = get_settings()

# 确保输出目录存在后再挂载
if os.path.exists(settings.OUTPUT_DIR):
    app.mount("/outputs", StaticFiles(directory=settings.OUTPUT_DIR), name="outputs")

if os.path.exists(settings.UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


# ===== 根路径健康检查 =====
@app.get("/", tags=["系统"])
async def root():
    """系统健康检查接口"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["系统"])
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}
