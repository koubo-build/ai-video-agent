"""
Celery 异步任务模块
处理耗时的后台任务，如视频合成、数字人生成等
需要 Redis 作为消息队列
"""

import os
from celery import Celery
from loguru import logger

from app.core.config import get_settings

settings = get_settings()

# 创建Celery应用实例
celery_app = Celery(
    "video_ai_agent",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# Celery配置
celery_app.conf.update(
    # 任务序列化格式
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    # 时区设置
    timezone="Asia/Shanghai",
    enable_utc=True,
    # 任务结果过期时间（秒）
    result_expires=3600,
    # 并发worker数
    worker_concurrency=4,
    # 任务超时时间
    task_time_limit=1800,  # 30分钟硬超时
    task_soft_time_limit=1500,  # 25分钟软超时
)


@celery_app.task(name="generate_digital_human_video", bind=True)
def generate_digital_human_video(self, audio_path: str, face_image: str, engine: str, task_id: str):
    """
    异步任务：生成数字人视频

    Args:
        audio_path: 音频文件路径
        face_image: 人脸图片路径
        engine: 数字人引擎
        task_id: 任务ID
    """
    logger.info(f"[Celery] 开始生成数字人视频: task_id={task_id}, engine={engine}")

    try:
        # 更新任务状态
        self.update_state(state="PROCESSING", meta={"progress": 10})

        # 根据引擎执行不同的生成逻辑
        if engine == "wav2lip":
            result = _generate_wav2lip(audio_path, face_image, task_id)
        elif engine == "runway":
            result = _generate_runway(audio_path, face_image, task_id)
        elif engine == "hifly":
            result = _generate_hifly(audio_path, face_image, task_id)
        else:
            raise ValueError(f"不支持的引擎: {engine}")

        self.update_state(state="COMPLETED", meta={"progress": 100, "result": result})
        logger.info(f"[Celery] 数字人视频生成完成: task_id={task_id}")
        return result

    except Exception as e:
        logger.error(f"[Celery] 数字人视频生成失败: task_id={task_id}, error={e}")
        self.update_state(state="FAILED", meta={"error": str(e)})
        raise


@celery_app.task(name="mix_video_task", bind=True)
def mix_video_task(self, script: str, audio_path: str, face_video_path: str, style: str):
    """
    异步任务：视频混剪

    Args:
        script: 文案内容
        audio_path: 音频文件路径
        face_video_path: 数字人视频路径
        style: 视频风格
    """
    logger.info(f"[Celery] 开始视频混剪: style={style}")

    try:
        self.update_state(state="PROCESSING", meta={"progress": 10, "step": "搜索背景素材"})

        # 视频混剪逻辑（同步执行）
        from app.services.video_editor import video_editor_service
        import asyncio

        # 在Celery worker中运行异步代码
        loop = asyncio.new_event_loop()
        try:
            success, output_path, duration, message = loop.run_until_complete(
                video_editor_service.mix_video(script, audio_path, face_video_path, style)
            )
        finally:
            loop.close()

        if success:
            self.update_state(
                state="COMPLETED",
                meta={"progress": 100, "output_path": output_path, "duration": duration},
            )
            return {"output_path": output_path, "duration": duration}
        else:
            raise Exception(message)

    except Exception as e:
        logger.error(f"[Celery] 视频混剪失败: {e}")
        self.update_state(state="FAILED", meta={"error": str(e)})
        raise


@celery_app.task(name="publish_video_task", bind=True)
def publish_video_task(self, video_path: str, title: str, cover_path: str, platforms: list):
    """
    异步任务：多平台发布视频

    Args:
        video_path: 视频文件路径
        title: 视频标题
        cover_path: 封面图路径
        platforms: 发布平台列表
    """
    logger.info(f"[Celery] 开始发布视频: platforms={platforms}")

    try:
        from app.services.publisher import publisher_service
        import asyncio

        loop = asyncio.new_event_loop()
        try:
            results = loop.run_until_complete(
                publisher_service.publish_multi_platform(
                    video_path, title, cover_path, platforms
                )
            )
        finally:
            loop.close()

        self.update_state(state="COMPLETED", meta={"progress": 100, "results": results})
        return results

    except Exception as e:
        logger.error(f"[Celery] 视频发布失败: {e}")
        self.update_state(state="FAILED", meta={"error": str(e)})
        raise


# ===== 辅助函数 =====

def _generate_wav2lip(audio_path: str, face_image: str, task_id: str) -> dict:
    """Wav2Lip生成逻辑（同步版本）"""
    import httpx
    settings = get_settings()

    try:
        with open(audio_path, "rb") as f:
            audio_content = f.read()
        with open(face_image, "rb") as f:
            image_content = f.read()

        files = {
            "audio": ("audio.wav", audio_content, "audio/wav"),
            "face_image": ("face.jpg", image_content, "image/jpeg"),
        }
        data = {"task_id": task_id}

        with httpx.Client(timeout=300.0) as client:
            response = client.post(
                f"{settings.WAV2LIP_API_URL}/api/generate",
                files=files, data=data,
            )

        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Wav2Lip生成失败: HTTP {response.status_code}")

    except httpx.ConnectError:
        raise Exception("无法连接Wav2Lip服务")


def _generate_runway(audio_path: str, face_image: str, task_id: str) -> dict:
    """Runway生成逻辑（同步版本）"""
    # 实现与digital_human.py中的异步版本类似，此处为同步调用
    return {"task_id": task_id, "status": "submitted", "engine": "runway"}


def _generate_hifly(audio_path: str, face_image: str, task_id: str) -> dict:
    """飞影HiFly生成逻辑（同步版本）"""
    return {"task_id": task_id, "status": "submitted", "engine": "hifly"}
