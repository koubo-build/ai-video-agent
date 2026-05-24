"""
配置管理模块
使用 pydantic-settings 读取环境变量，提供统一的配置管理
所有 API Key、模型模式、服务地址等均在此处管理
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """全局配置类，自动从 .env 文件和环境变量读取配置"""

    # ==================== 应用基础配置 ====================
    APP_NAME: str = "短视频AI智能体"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, description="调试模式开关")
    HOST: str = Field(default="0.0.0.0", description="服务监听地址")
    PORT: int = Field(default=8000, description="服务监听端口")

    # ==================== API Key 配置 ====================
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API密钥")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, description="Anthropic Claude API密钥")
    ELEVENLABS_API_KEY: Optional[str] = Field(default=None, description="ElevenLabs语音合成API密钥")
    RUNWAY_API_KEY: Optional[str] = Field(default=None, description="Runway数字人视频API密钥")
    PEXELS_API_KEY: Optional[str] = Field(default=None, description="Pexels素材搜索API密钥")
    DOUYIN_COOKIE: Optional[str] = Field(default=None, description="抖音Cookie，用于文案提取")
    XIAOHONGSHU_COOKIE: Optional[str] = Field(default=None, description="小红书Cookie，用于文案提取")

    # ==================== 本地模型服务配置 ====================
    OLLAMA_BASE_URL: str = Field(default="http://localhost:11434", description="Ollama本地模型服务地址")
    RVC_API_URL: str = Field(default="http://localhost:7865", description="RVC声音克隆服务地址")
    WAV2LIP_API_URL: str = Field(default="http://localhost:7860", description="Wav2Lip数字人服务地址")

    # ==================== 模型模式配置（cloud=云端, local=本地）====================
    SCRIPT_MODEL_MODE: str = Field(default="cloud", description="文案改写模型模式: cloud|local")
    VOICE_MODEL_MODE: str = Field(default="cloud", description="语音合成模型模式: cloud|local")
    DIGITAL_HUMAN_MODEL_MODE: str = Field(default="local", description="数字人模型模式: cloud|local")
    VIDEO_EDIT_MODEL_MODE: str = Field(default="local", description="视频混剪模型模式: cloud|local")

    # ==================== 云端模型名称配置 ====================
    OPENAI_MODEL: str = Field(default="gpt-4o", description="OpenAI模型名称")
    ANTHROPIC_MODEL: str = Field(default="claude-sonnet-4-20250514", description="Anthropic模型名称")
    OLLAMA_MODEL: str = Field(default="qwen2.5:7b", description="Ollama本地模型名称")

    # ==================== 数据库配置 ====================
    DATABASE_URL: str = Field(default="sqlite:///./data/app.db", description="SQLite数据库连接地址")

    # ==================== Celery 配置 ====================
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", description="Celery消息队列地址")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/1", description="Celery结果存储地址")

    # ==================== 文件存储配置 ====================
    UPLOAD_DIR: str = Field(default="./data/uploads", description="上传文件存储目录")
    OUTPUT_DIR: str = Field(default="./data/outputs", description="输出文件存储目录")
    MUSIC_DIR: str = Field(default="./data/music", description="背景音乐存储目录")
    MAX_UPLOAD_SIZE: int = Field(default=100 * 1024 * 1024, description="最大上传文件大小(字节)，默认100MB")

    # ==================== 飞影数字人配置 ====================
    HIFLY_API_URL: str = Field(default="https://api.hifly.ai", description="飞影数字人API地址")
    HIFLY_API_KEY: Optional[str] = Field(default=None, description="飞影数字人API密钥")

    # ==================== B站发布配置 ====================
    BILIBILI_SESSDATA: Optional[str] = Field(default=None, description="B站登录SESSDATA")
    BILIBILI_BILI_JCT: Optional[str] = Field(default=None, description="B站CSRF Token")
    BILIBILI_DEDEUSERID: Optional[str] = Field(default=None, description="B站用户ID")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


@lru_cache()
def get_settings() -> Settings:
    """获取全局配置单例，使用缓存避免重复读取"""
    return Settings()
