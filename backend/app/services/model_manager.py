"""
模型状态管理服务
检测各模型健康状态，提供自动重启能力
"""

import os
import time
import httpx
from loguru import logger
from typing import Dict, List, Optional
from datetime import datetime

from app.core.config import get_settings
from app.models.schemas import ModelStatus, ModelStatusEnum


class ModelManagerService:
    """模型状态管理服务"""

    def __init__(self):
        self.settings = get_settings()
        # 模型服务配置：名称、健康检查URL、类型
        self._model_configs = {
            "ollama": {
                "name": "Ollama本地模型",
                "health_url": f"{self.settings.OLLAMA_BASE_URL}/api/tags",
                "method": "GET",
            },
            "rvc": {
                "name": "RVC声音克隆",
                "health_url": f"{self.settings.RVC_API_URL}/api/health",
                "method": "GET",
            },
            "wav2lip": {
                "name": "Wav2Lip数字人",
                "health_url": f"{self.settings.WAV2LIP_API_URL}/api/health",
                "method": "GET",
            },
            "openai": {
                "name": "OpenAI API",
                "health_url": "https://api.openai.com/v1/models",
                "method": "GET",
                "headers": {"Authorization": f"Bearer {self.settings.OPENAI_API_KEY}"},
            },
            "elevenlabs": {
                "name": "ElevenLabs API",
                "health_url": "https://api.elevenlabs.io/v1/voices",
                "method": "GET",
                "headers": {"xi-api-key": self.settings.ELEVENLABS_API_KEY},
            },
        }
        # 缓存的模型状态
        self._status_cache: Dict[str, ModelStatus] = {}

    async def check_all_models(self) -> List[ModelStatus]:
        """
        检查所有模型服务的健康状态

        Returns:
            模型状态列表
        """
        logger.info("开始检查所有模型服务状态...")

        statuses = []
        for model_key, config in self._model_configs.items():
            status = await self._check_model(model_key, config)
            statuses.append(status)
            self._status_cache[model_key] = status

        running_count = sum(1 for s in statuses if s.status == ModelStatusEnum.running)
        logger.info(f"模型状态检查完成: {running_count}/{len(statuses)} 个服务运行中")

        return statuses

    async def _check_model(self, model_key: str, config: dict) -> ModelStatus:
        """
        检查单个模型服务状态

        Args:
            model_key: 模型标识
            config: 模型配置

        Returns:
            模型状态
        """
        start_time = time.time()

        try:
            headers = config.get("headers", {})
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    config["health_url"], headers=headers
                )

            latency_ms = (time.time() - start_time) * 1000

            if response.status_code == 200:
                return ModelStatus(
                    name=config["name"],
                    status=ModelStatusEnum.running,
                    latency_ms=round(latency_ms, 1),
                    last_check=datetime.now(),
                    error_message=None,
                )
            else:
                return ModelStatus(
                    name=config["name"],
                    status=ModelStatusEnum.error,
                    latency_ms=round(latency_ms, 1),
                    last_check=datetime.now(),
                    error_message=f"HTTP {response.status_code}",
                )

        except httpx.ConnectError:
            return ModelStatus(
                name=config["name"],
                status=ModelStatusEnum.stopped,
                latency_ms=None,
                last_check=datetime.now(),
                error_message="连接失败，服务未启动",
            )
        except httpx.TimeoutException:
            return ModelStatus(
                name=config["name"],
                status=ModelStatusEnum.error,
                latency_ms=None,
                last_check=datetime.now(),
                error_message="请求超时",
            )
        except Exception as e:
            return ModelStatus(
                name=config["name"],
                status=ModelStatusEnum.error,
                latency_ms=None,
                last_check=datetime.now(),
                error_message=str(e),
            )

    async def restart_model(self, model_name: str) -> tuple:
        """
        重启指定模型服务

        Args:
            model_name: 模型名称

        Returns:
            (success, message) 元组
        """
        try:
            logger.info(f"尝试重启模型: {model_name}")

            # 查找对应的模型配置
            target_key = None
            for key, config in self._model_configs.items():
                if key == model_name or config["name"] == model_name:
                    target_key = key
                    break

            if not target_key:
                return False, f"未找到模型: {model_name}"

            config = self._model_configs[target_key]

            # 对于本地服务，尝试通过Docker/systemd等方式重启
            if target_key in ("ollama", "rvc", "wav2lip"):
                return await self._restart_local_service(target_key, config)
            else:
                # 云端API不需要重启
                return False, f"云端服务 {config['name']} 无需重启，请检查API Key配置"

        except Exception as e:
            logger.error(f"重启模型异常: {e}")
            return False, f"重启失败: {str(e)}"

    async def _restart_local_service(self, service_key: str, config: dict) -> tuple:
        """
        重启本地服务

        Args:
            service_key: 服务标识
            config: 服务配置

        Returns:
            (success, message) 元组
        """
        try:
            # 尝试发送重启命令到服务
            restart_urls = {
                "ollama": None,  # Ollama没有重启API
                "rvc": f"{self.settings.RVC_API_URL}/api/restart",
                "wav2lip": f"{self.settings.WAV2LIP_API_URL}/api/restart",
            }

            restart_url = restart_urls.get(service_key)
            if restart_url:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(restart_url)

                if response.status_code == 200:
                    logger.info(f"{config['name']}重启命令已发送")
                    # 等待服务恢复
                    import asyncio
                    await asyncio.sleep(5)

                    # 重新检查状态
                    status = await self._check_model(service_key, config)
                    if status.status == ModelStatusEnum.running:
                        return True, f"{config['name']}重启成功"
                    else:
                        return True, f"{config['name']}重启命令已发送，服务正在恢复中"

            # 如果没有重启API，返回提示信息
            logger.warning(f"{config['name']}不支持API重启，需手动操作")

            # 尝试通过Docker命令重启（如果适用）
            docker_names = {
                "ollama": "ollama",
                "rvc": "rvc-webui",
                "wav2lip": "wav2lip",
            }
            docker_name = docker_names.get(service_key, service_key)

            return False, (
                f"{config['name']}不支持API重启。"
                f"请手动执行: docker restart {docker_name}"
            )

        except Exception as e:
            logger.error(f"重启本地服务异常: {e}")
            return False, f"重启失败: {str(e)}"

    def get_recent_logs(self, limit: int = 50) -> List[Dict]:
        """
        获取最近的日志记录
        从loguru日志文件中读取

        Args:
            limit: 最大返回条数

        Returns:
            日志条目列表
        """
        try:
            log_entries = []

            # 尝试从loguru的日志文件中读取
            # loguru默认会输出到stderr，如果配置了文件输出则从文件读取
            log_file_path = os.path.join(
                os.path.dirname(self.settings.OUTPUT_DIR),
                "logs", "app.log"
            )

            if os.path.exists(log_file_path):
                with open(log_file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()

                # 取最后N行
                recent_lines = lines[-limit:] if len(lines) > limit else lines

                for line in recent_lines:
                    line = line.strip()
                    if not line:
                        continue

                    # 尝试解析loguru格式的时间戳和级别
                    # loguru默认格式: 2024-01-01 12:00:00.000 | LEVEL | ...
                    parts = line.split(" | ")
                    if len(parts) >= 2:
                        timestamp_str = parts[0].strip()
                        level = parts[1].strip() if len(parts) > 1 else "INFO"
                        message = " | ".join(parts[2:]).strip() if len(parts) > 2 else line

                        log_entries.append({
                            "timestamp": timestamp_str,
                            "level": level,
                            "message": message,
                        })
                    else:
                        log_entries.append({
                            "timestamp": datetime.now().isoformat(),
                            "level": "INFO",
                            "message": line,
                        })
            else:
                # 没有日志文件，返回空列表
                log_entries.append({
                    "timestamp": datetime.now().isoformat(),
                    "level": "INFO",
                    "message": "暂无日志文件，日志功能将在服务运行后自动生成",
                })

            return log_entries

        except Exception as e:
            logger.error(f"获取日志失败: {e}")
            return [{
                "timestamp": datetime.now().isoformat(),
                "level": "ERROR",
                "message": f"获取日志失败: {str(e)}",
            }]


# 创建全局服务实例
model_manager_service = ModelManagerService()
