"""
依赖注入模块
定义 FastAPI 路由中常用的依赖项
包括：配置注入、数据库会话注入、通用验证等
"""

from typing import Generator
from fastapi import Depends, HTTPException, UploadFile, status

from app.core.config import Settings, get_settings
from app.core.database import SessionLocal


def get_app_settings() -> Settings:
    """获取应用配置的依赖注入"""
    return get_settings()


def get_db_session() -> Generator:
    """获取数据库会话的依赖注入"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def validate_audio_file(audio_file: UploadFile) -> UploadFile:
    """
    验证上传的音频文件格式
    仅允许 mp3/wav/m4a/ogg 格式
    """
    if not audio_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件名不能为空",
        )

    allowed_extensions = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
    file_ext = audio_file.filename[audio_file.filename.rfind("."):].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的音频格式: {file_ext}，仅支持 {', '.join(allowed_extensions)}",
        )

    return audio_file


async def validate_image_file(image_file: UploadFile) -> UploadFile:
    """
    验证上传的图片文件格式
    仅允许 jpg/png/webp 格式
    """
    if not image_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件名不能为空",
        )

    allowed_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    file_ext = image_file.filename[image_file.filename.rfind("."):].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的图片格式: {file_ext}，仅支持 {', '.join(allowed_extensions)}",
        )

    return image_file
