"""
声音克隆服务
支持两种模式：RVC（本地）和 ElevenLabs（云端）
"""

import os
import uuid
import aiofiles
import httpx
from loguru import logger
from typing import Tuple
from datetime import datetime

from app.core.config import get_settings


class VoiceCloneService:
    """声音克隆服务"""

    def __init__(self):
        self.settings = get_settings()
        # 确保上传目录存在
        os.makedirs(self.settings.UPLOAD_DIR, exist_ok=True)
        # 声音存储目录
        self.voices_dir = os.path.join(self.settings.UPLOAD_DIR, "voices")
        os.makedirs(self.voices_dir, exist_ok=True)
        # 声音元数据文件
        self.voices_meta_path = os.path.join(self.voices_dir, "voices_meta.json")
        self._init_voices_meta()

    def _init_voices_meta(self):
        """初始化声音元数据文件"""
        if not os.path.exists(self.voices_meta_path):
            with open(self.voices_meta_path, "w", encoding="utf-8") as f:
                import json
                json.dump({"voices": []}, f, ensure_ascii=False, indent=2)

    async def clone_voice(
        self, audio_file_content: bytes, filename: str, voice_name: str, mode: str
    ) -> Tuple[bool, str, str, str]:
        """
        克隆声音

        Args:
            audio_file_content: 音频文件二进制内容
            filename: 原始文件名
            voice_name: 声音名称
            mode: 克隆模式 (rvc/elevenlabs)

        Returns:
            (success, voice_id, voice_name, message) 元组
        """
        try:
            logger.info(f"开始声音克隆: mode={mode}, voice_name={voice_name}")

            # 生成唯一声音ID
            voice_id = str(uuid.uuid4())[:8]

            # 保存原始音频文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_ext = os.path.splitext(filename)[1] or ".wav"
            saved_filename = f"clone_{voice_id}_{timestamp}{file_ext}"
            saved_path = os.path.join(self.voices_dir, saved_filename)

            async with aiofiles.open(saved_path, "wb") as f:
                await f.write(audio_file_content)

            logger.info(f"音频文件已保存: {saved_path}")

            # 根据模式调用不同的克隆服务
            if mode == "rvc":
                success, message = await self._clone_rvc(saved_path, voice_id, voice_name)
            elif mode == "elevenlabs":
                success, message = await self._clone_elevenlabs(saved_path, voice_id, voice_name)
            else:
                return False, "", voice_name, f"不支持的克隆模式: {mode}"

            if success:
                # 保存声音元数据
                self._save_voice_meta(voice_id, voice_name, mode, saved_path)
                logger.info(f"声音克隆成功: voice_id={voice_id}")
                return True, voice_id, voice_name, message
            else:
                return False, "", voice_name, message

        except Exception as e:
            logger.error(f"声音克隆异常: {e}")
            return False, "", voice_name, f"克隆失败: {str(e)}"

    async def _clone_rvc(self, audio_path: str, voice_id: str, voice_name: str) -> Tuple[bool, str]:
        """
        使用RVC进行本地声音克隆

        Args:
            audio_path: 音频文件路径
            voice_id: 声音ID
            voice_name: 声音名称

        Returns:
            (success, message) 元组
        """
        try:
            rvc_url = f"{self.settings.RVC_API_URL}/api/clone"

            # 读取音频文件
            async with aiofiles.open(audio_path, "rb") as f:
                audio_content = await f.read()

            # 调用RVC API进行声音克隆
            files = {
                "audio": (os.path.basename(audio_path), audio_content, "audio/wav"),
            }
            data = {
                "voice_id": voice_id,
                "voice_name": voice_name,
            }

            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(rvc_url, files=files, data=data)

            if response.status_code == 200:
                return True, "RVC声音克隆成功"
            else:
                logger.error(f"RVC克隆失败: status={response.status_code}")
                return False, f"RVC克隆失败: HTTP {response.status_code}"

        except httpx.ConnectError:
            logger.error(f"无法连接RVC服务: {self.settings.RVC_API_URL}")
            # 即使RVC服务不可用，也记录声音信息（稍后可手动训练）
            logger.warning("RVC服务不可用，已保存音频文件，待服务可用后可重新训练")
            return True, "音频已保存，RVC服务暂不可用，稍后可手动训练"
        except Exception as e:
            logger.error(f"RVC克隆异常: {e}")
            return False, f"RVC克隆失败: {str(e)}"

    async def _clone_elevenlabs(self, audio_path: str, voice_id: str, voice_name: str) -> Tuple[bool, str]:
        """
        使用ElevenLabs API进行云端声音克隆

        Args:
            audio_path: 音频文件路径
            voice_id: 声音ID
            voice_name: 声音名称

        Returns:
            (success, message) 元组
        """
        try:
            if not self.settings.ELEVENLABS_API_KEY:
                return False, "未配置ElevenLabs API Key"

            url = "https://api.elevenlabs.io/v1/voices/add"
            headers = {
                "xi-api-key": self.settings.ELEVENLABS_API_KEY,
            }

            # 读取音频文件
            async with aiofiles.open(audio_path, "rb") as f:
                audio_content = await f.read()

            files = {
                "files": (os.path.basename(audio_path), audio_content, "audio/mpeg"),
            }
            data = {
                "name": f"{voice_name}_{voice_id}",
                "description": f"Cloned voice: {voice_name}",
            }

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, files=files, data=data, headers=headers)

            if response.status_code == 200:
                result = response.json()
                elevenlabs_voice_id = result.get("voice_id", "")
                logger.info(f"ElevenLabs克隆成功: voice_id={elevenlabs_voice_id}")
                return True, "ElevenLabs声音克隆成功"
            else:
                logger.error(f"ElevenLabs克隆失败: status={response.status_code}, body={response.text[:200]}")
                return False, f"ElevenLabs克隆失败: HTTP {response.status_code}"

        except Exception as e:
            logger.error(f"ElevenLabs克隆异常: {e}")
            return False, f"ElevenLabs克隆失败: {str(e)}"

    def _save_voice_meta(self, voice_id: str, voice_name: str, mode: str, audio_path: str):
        """
        保存声音元数据到本地JSON文件

        Args:
            voice_id: 声音ID
            voice_name: 声音名称
            mode: 克隆模式
            audio_path: 音频文件路径
        """
        import json

        try:
            with open(self.voices_meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

            meta["voices"].append({
                "voice_id": voice_id,
                "voice_name": voice_name,
                "mode": mode,
                "audio_path": audio_path,
                "created_at": datetime.now().isoformat(),
            })

            with open(self.voices_meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)

        except Exception as e:
            logger.error(f"保存声音元数据失败: {e}")

    def get_voices_list(self) -> list:
        """
        获取已克隆的声音列表

        Returns:
            声音信息列表
        """
        import json

        try:
            with open(self.voices_meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            return meta.get("voices", [])
        except Exception as e:
            logger.error(f"读取声音列表失败: {e}")
            return []


# 创建全局服务实例
voice_clone_service = VoiceCloneService()
