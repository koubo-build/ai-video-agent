"""
语音合成服务
支持三种引擎：Edge-TTS（免费）、ElevenLabs（付费）、CosyVoice（付费）
"""

import os
import asyncio
import aiofiles
import edge_tts
import httpx
from loguru import logger
from typing import Tuple, Optional
from datetime import datetime

from app.core.config import get_settings


class TTSService:
    """语音合成服务"""

    def __init__(self):
        self.settings = get_settings()
        # 确保输出目录存在
        os.makedirs(self.settings.OUTPUT_DIR, exist_ok=True)

    async def synthesize(
        self, text: str, voice_id: str, engine: str
    ) -> Tuple[bool, str, float, str]:
        """
        文案转语音

        Args:
            text: 要合成的文案内容
            voice_id: 声音ID/名称
            engine: 合成引擎 (edge-tts/elevenlabs/cosyvoice)

        Returns:
            (success, audio_path, duration, message) 元组
        """
        try:
            logger.info(f"开始语音合成: engine={engine}, voice_id={voice_id}, text_len={len(text)}")

            if engine == "edge-tts":
                return await self._synthesize_edge_tts(text, voice_id)
            elif engine == "elevenlabs":
                return await self._synthesize_elevenlabs(text, voice_id)
            elif engine == "cosyvoice":
                return await self._synthesize_cosyvoice(text, voice_id)
            else:
                return False, "", 0.0, f"不支持的引擎: {engine}"

        except Exception as e:
            logger.error(f"语音合成异常: {e}")
            return False, "", 0.0, f"合成失败: {str(e)}"

    async def _synthesize_edge_tts(self, text: str, voice_id: str) -> Tuple[bool, str, float, str]:
        """
        使用Edge-TTS进行语音合成（免费）

        Args:
            text: 文案内容
            voice_id: Edge-TTS声音名称，如 zh-CN-XiaoxiaoNeural

        Returns:
            (success, audio_path, duration, message) 元组
        """
        try:
            # 生成输出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.settings.OUTPUT_DIR, f"tts_edge_{timestamp}.mp3")

            # 创建Edge-TTS通信对象
            communicate = edge_tts.Communicate(text, voice_id)

            # 异步保存音频文件
            await communicate.save(output_path)

            # 获取音频时长
            duration = await self._get_audio_duration(output_path)

            logger.info(f"Edge-TTS合成成功: path={output_path}, duration={duration:.1f}s")
            return True, output_path, duration, "合成成功"

        except Exception as e:
            logger.error(f"Edge-TTS合成失败: {e}")
            return False, "", 0.0, f"Edge-TTS合成失败: {str(e)}"

    async def _synthesize_elevenlabs(self, text: str, voice_id: str) -> Tuple[bool, str, float, str]:
        """
        使用ElevenLabs API进行语音合成（付费）

        Args:
            text: 文案内容
            voice_id: ElevenLabs声音ID

        Returns:
            (success, audio_path, duration, message) 元组
        """
        try:
            if not self.settings.ELEVENLABS_API_KEY:
                return False, "", 0.0, "未配置ElevenLabs API Key"

            # 生成输出文件路径
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.settings.OUTPUT_DIR, f"tts_eleven_{timestamp}.mp3")

            # 调用ElevenLabs API
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            headers = {
                "xi-api-key": self.settings.ELEVENLABS_API_KEY,
                "Content-Type": "application/json",
            }
            payload = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75,
                },
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)

            if response.status_code != 200:
                logger.error(f"ElevenLabs API调用失败: status={response.status_code}")
                return False, "", 0.0, f"ElevenLabs API调用失败: {response.status_code}"

            # 异步写入音频文件
            async with aiofiles.open(output_path, "wb") as f:
                await f.write(response.content)

            # 获取音频时长
            duration = await self._get_audio_duration(output_path)

            logger.info(f"ElevenLabs合成成功: path={output_path}, duration={duration:.1f}s")
            return True, output_path, duration, "合成成功"

        except Exception as e:
            logger.error(f"ElevenLabs合成失败: {e}")
            return False, "", 0.0, f"ElevenLabs合成失败: {str(e)}"

    async def _synthesize_cosyvoice(self, text: str, voice_id: str) -> Tuple[bool, str, float, str]:
        """
        使用CosyVoice进行语音合成（付费/本地部署）
        CosyVoice通常通过本地HTTP API提供服务

        Args:
            text: 文案内容
            voice_id: 声音ID

        Returns:
            (success, audio_path, duration, message) 元组
        """
        try:
            # CosyVoice本地API地址（与Ollama类似的本地服务）
            cosyvoice_url = os.environ.get("COSYVOICE_API_URL", "http://localhost:50000")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.settings.OUTPUT_DIR, f"tts_cosy_{timestamp}.wav")

            url = f"{cosyvoice_url}/api/tts"
            payload = {
                "text": text,
                "speaker_id": voice_id,
            }

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, json=payload)

            if response.status_code != 200:
                logger.error(f"CosyVoice API调用失败: status={response.status_code}")
                return False, "", 0.0, f"CosyVoice API调用失败: {response.status_code}"

            # 异步写入音频文件
            async with aiofiles.open(output_path, "wb") as f:
                await f.write(response.content)

            duration = await self._get_audio_duration(output_path)

            logger.info(f"CosyVoice合成成功: path={output_path}, duration={duration:.1f}s")
            return True, output_path, duration, "合成成功"

        except httpx.ConnectError:
            logger.error("无法连接CosyVoice服务")
            return False, "", 0.0, "无法连接CosyVoice服务，请确认服务已启动"
        except Exception as e:
            logger.error(f"CosyVoice合成失败: {e}")
            return False, "", 0.0, f"CosyVoice合成失败: {str(e)}"

    async def _get_audio_duration(self, audio_path: str) -> float:
        """
        获取音频文件时长
        通过moviepy获取，避免额外依赖

        Args:
            audio_path: 音频文件路径

        Returns:
            时长（秒）
        """
        try:
            # 使用edge-tts自带的方式获取时长
            # 先尝试用moviepy
            from moviepy.editor import AudioFileClip
            with AudioFileClip(audio_path) as audio:
                return audio.duration
        except Exception as e:
            logger.warning(f"获取音频时长失败: {e}，使用估算值")
            # 粗略估算：中文语速约4字/秒
            file_size = os.path.getsize(audio_path)
            # MP3 128kbps 约 16KB/s
            estimated_duration = file_size / (16 * 1024)
            return estimated_duration


# 创建全局服务实例
tts_service = TTSService()
