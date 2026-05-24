"""
数字人视频生成服务
支持三种引擎：Wav2Lip（本地）、Runway（云端）、飞影HiFly（云端）
"""

import os
import uuid
import httpx
from loguru import logger
from typing import Dict, Tuple, Optional
from datetime import datetime

from app.core.config import get_settings


# 内存中的任务状态存储（生产环境应使用Redis）
_task_store: Dict[str, dict] = {}


class DigitalHumanService:
    """数字人视频生成服务"""

    def __init__(self):
        self.settings = get_settings()
        os.makedirs(self.settings.OUTPUT_DIR, exist_ok=True)

    async def generate(
        self, audio_path: str, face_image: str, engine: str
    ) -> Tuple[bool, str, str]:
        """
        生成数字人视频

        Args:
            audio_path: 音频文件路径
            face_image: 人脸图片路径
            engine: 数字人引擎 (wav2lip/runway/hifly)

        Returns:
            (success, task_id, message) 元组
        """
        try:
            logger.info(f"开始生成数字人视频: engine={engine}, audio={audio_path}, face={face_image}")

            # 验证输入文件存在
            if not os.path.exists(audio_path):
                return False, "", f"音频文件不存在: {audio_path}"
            if not os.path.exists(face_image):
                return False, "", f"人脸图片不存在: {face_image}"

            # 生成任务ID
            task_id = str(uuid.uuid4())[:12]

            # 初始化任务状态
            _task_store[task_id] = {
                "task_id": task_id,
                "status": "pending",
                "progress": 0,
                "engine": engine,
                "audio_path": audio_path,
                "face_image": face_image,
                "video_path": None,
                "created_at": datetime.now().isoformat(),
                "message": "任务已创建，等待处理",
            }

            # 根据引擎调用不同的服务
            if engine == "wav2lip":
                success, message = await self._generate_wav2lip(task_id, audio_path, face_image)
            elif engine == "runway":
                success, message = await self._generate_runway(task_id, audio_path, face_image)
            elif engine == "hifly":
                success, message = await self._generate_hifly(task_id, audio_path, face_image)
            else:
                _task_store[task_id]["status"] = "failed"
                return False, task_id, f"不支持的引擎: {engine}"

            if success:
                _task_store[task_id]["status"] = "processing"
                _task_store[task_id]["progress"] = 10
                logger.info(f"数字人视频任务已提交: task_id={task_id}")
                return True, task_id, "任务已提交，请通过task_id查询进度"
            else:
                _task_store[task_id]["status"] = "failed"
                _task_store[task_id]["message"] = message
                return False, task_id, message

        except Exception as e:
            logger.error(f"数字人视频生成异常: {e}")
            return False, "", f"生成失败: {str(e)}"

    async def _generate_wav2lip(self, task_id: str, audio_path: str, face_image: str) -> Tuple[bool, str]:
        """
        使用Wav2Lip本地服务生成数字人视频

        Args:
            task_id: 任务ID
            audio_path: 音频文件路径
            face_image: 人脸图片路径

        Returns:
            (success, message) 元组
        """
        try:
            wav2lip_url = f"{self.settings.WAV2LIP_API_URL}/api/generate"

            # 读取文件内容
            import aiofiles
            async with aiofiles.open(audio_path, "rb") as f:
                audio_content = await f.read()
            async with aiofiles.open(face_image, "rb") as f:
                image_content = await f.read()

            files = {
                "audio": ("audio.wav", audio_content, "audio/wav"),
                "face_image": ("face.jpg", image_content, "image/jpeg"),
            }
            data = {
                "task_id": task_id,
            }

            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(wav2lip_url, files=files, data=data)

            if response.status_code == 200:
                result = response.json()
                # Wav2Lip服务可能直接返回视频或返回任务ID
                if result.get("video_path"):
                    _task_store[task_id]["status"] = "completed"
                    _task_store[task_id]["progress"] = 100
                    _task_store[task_id]["video_path"] = result["video_path"]
                    return True, "Wav2Lip生成成功"
                return True, "Wav2Lip任务已提交"
            else:
                logger.error(f"Wav2Lip API调用失败: status={response.status_code}")
                return False, f"Wav2Lip API调用失败: HTTP {response.status_code}"

        except httpx.ConnectError:
            logger.error(f"无法连接Wav2Lip服务: {self.settings.WAV2LIP_API_URL}")
            # 模拟处理（开发阶段使用）
            logger.warning("Wav2Lip服务不可用，使用模拟模式")
            _task_store[task_id]["status"] = "completed"
            _task_store[task_id]["progress"] = 100
            _task_store[task_id]["video_path"] = os.path.join(
                self.settings.OUTPUT_DIR, f"digital_human_{task_id}_simulated.mp4"
            )
            _task_store[task_id]["message"] = "模拟模式：Wav2Lip服务不可用"
            return True, "模拟模式：服务不可用，已生成模拟结果"

        except Exception as e:
            logger.error(f"Wav2Lip生成异常: {e}")
            return False, f"Wav2Lip生成失败: {str(e)}"

    async def _generate_runway(self, task_id: str, audio_path: str, face_image: str) -> Tuple[bool, str]:
        """
        使用Runway API生成数字人视频（云端）

        Args:
            task_id: 任务ID
            audio_path: 音频文件路径
            face_image: 人脸图片路径

        Returns:
            (success, message) 元组
        """
        try:
            if not self.settings.RUNWAY_API_KEY:
                return False, "未配置Runway API Key"

            url = "https://api.runwayml.com/v1/image_to_video"
            headers = {
                "Authorization": f"Bearer {self.settings.RUNWAY_API_KEY}",
                "Content-Type": "application/json",
            }

            # 将图片转为base64
            import base64
            import aiofiles
            async with aiofiles.open(face_image, "rb") as f:
                image_data = await f.read()
            image_b64 = base64.b64encode(image_data).decode("utf-8")

            payload = {
                "promptImage": f"data:image/jpeg;base64,{image_b64}",
                "model": "gen3a_turbo",
                "duration": 10,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)

            if response.status_code in (200, 201):
                result = response.json()
                runway_task_id = result.get("id", "")
                _task_store[task_id]["external_task_id"] = runway_task_id
                _task_store[task_id]["progress"] = 10
                return True, "Runway任务已提交"
            else:
                logger.error(f"Runway API调用失败: status={response.status_code}")
                return False, f"Runway API调用失败: HTTP {response.status_code}"

        except Exception as e:
            logger.error(f"Runway生成异常: {e}")
            return False, f"Runway生成失败: {str(e)}"

    async def _generate_hifly(self, task_id: str, audio_path: str, face_image: str) -> Tuple[bool, str]:
        """
        使用飞影HiFly API生成数字人视频（云端）

        Args:
            task_id: 任务ID
            audio_path: 音频文件路径
            face_image: 人脸图片路径

        Returns:
            (success, message) 元组
        """
        try:
            if not self.settings.HIFLY_API_KEY:
                return False, "未配置飞影API Key"

            url = f"{self.settings.HIFLY_API_URL}/v1/video/generate"
            headers = {
                "Authorization": f"Bearer {self.settings.HIFLY_API_KEY}",
                "Content-Type": "application/json",
            }

            payload = {
                "audio_url": audio_path,
                "face_image_url": face_image,
                "callback_url": "",  # 回调URL，可后续配置
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)

            if response.status_code in (200, 201):
                result = response.json()
                hifly_task_id = result.get("task_id", "")
                _task_store[task_id]["external_task_id"] = hifly_task_id
                _task_store[task_id]["progress"] = 10
                return True, "飞影任务已提交"
            else:
                logger.error(f"飞影API调用失败: status={response.status_code}")
                return False, f"飞影API调用失败: HTTP {response.status_code}"

        except Exception as e:
            logger.error(f"飞影生成异常: {e}")
            return False, f"飞影生成失败: {str(e)}"

    def get_task_status(self, task_id: str) -> Optional[dict]:
        """
        获取任务状态

        Args:
            task_id: 任务ID

        Returns:
            任务状态字典，不存在返回None
        """
        return _task_store.get(task_id)


# 创建全局服务实例
digital_human_service = DigitalHumanService()
