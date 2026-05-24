"""
AI文案改写服务
支持三种风格改写：悬疑风、知识科普风、情感共鸣风
支持云端模型（OpenAI/Claude）和本地模型（Ollama）
同时提供标题生成功能
"""

import json
import httpx
from loguru import logger
from typing import Dict, List, Tuple

from app.core.config import get_settings


# ==================== 风格对应的系统提示词 ====================

STYLE_SYSTEM_PROMPTS: Dict[str, str] = {
    "suspense": (
        "你是一位短视频文案改写专家，擅长悬疑风格文案创作。\n"
        "改写要求：\n"
        "1. 制造悬念：开头用疑问句或神秘描述吸引注意力\n"
        "2. 层层递进：每个段落都要留下悬念，引导观众继续看下去\n"
        "3. 结尾反转：在最后给出出乎意料的结论或揭示真相\n"
        "4. 节奏紧凑：短句为主，每句话都要推进故事\n"
        "5. 语气词运用：适当使用'竟然'、'没想到'、'但事实是'等悬念词\n"
        "请直接输出改写后的文案，不要有任何前缀说明。"
    ),
    "knowledge": (
        "你是一位短视频文案改写专家，擅长知识科普风格文案创作。\n"
        "改写要求：\n"
        "1. 数据支撑：引用具体数据、研究或权威来源增强可信度\n"
        "2. 逻辑清晰：按照'现象→原因→影响→解决方案'的结构组织内容\n"
        "3. 通俗易懂：用类比和日常例子解释复杂概念，避免专业术语堆砌\n"
        "4. 要点突出：关键信息用数字标记，方便观众记忆\n"
        "5. 互动引导：结尾抛出思考题，引导观众评论互动\n"
        "请直接输出改写后的文案，不要有任何前缀说明。"
    ),
    "emotional": (
        "你是一位短视频文案改写专家，擅长情感共鸣风格文案创作。\n"
        "改写要求：\n"
        "1. 情感渲染：用细腻的情感描写触动观众内心\n"
        "2. 生活场景：描绘观众熟悉的日常场景，增强代入感\n"
        "3. 引发共鸣：说出观众想说但说不出的感受\n"
        "4. 金句点缀：在关键位置加入一句有力量的话，便于传播\n"
        "5. 温暖收尾：以鼓励或治愈的话语结束，给观众力量\n"
        "请直接输出改写后的文案，不要有任何前缀说明。"
    ),
}


class RewriterService:
    """文案改写服务，支持多种风格和模型"""

    def __init__(self):
        self.settings = get_settings()

    async def rewrite(self, text: str, style: str, model_mode: str) -> Tuple[bool, str, str]:
        """
        改写文案

        Args:
            text: 原始文案
            style: 改写风格 (suspense/knowledge/emotional)
            model_mode: 模型模式 (cloud/local)

        Returns:
            (success, rewritten_text, message) 元组
        """
        try:
            logger.info(f"开始改写文案: style={style}, model_mode={model_mode}, text_len={len(text)}")

            # 获取对应风格的系统提示词
            system_prompt = STYLE_SYSTEM_PROMPTS.get(style, STYLE_SYSTEM_PROMPTS["suspense"])

            # 构造用户消息
            user_message = f"请将以下文案改写为{style}风格：\n\n{text}"

            # 根据模型模式选择不同的调用方式
            if model_mode == "cloud":
                result = await self._call_cloud_model(system_prompt, user_message)
            else:
                result = await self._call_local_model(system_prompt, user_message)

            if result:
                logger.info(f"文案改写成功: output_len={len(result)}")
                return True, result, "改写成功"
            else:
                return False, "", "模型返回为空"

        except Exception as e:
            logger.error(f"文案改写异常: {e}")
            return False, "", f"改写失败: {str(e)}"

    async def generate_title(self, text: str) -> Tuple[bool, str, List[str], List[str], str]:
        """
        根据文案内容生成标题、关键词、情感词和钩子句

        Args:
            text: 文案内容

        Returns:
            (success, title, keywords, emotion_words, hook) 元组
        """
        try:
            logger.info(f"开始生成标题: text_len={len(text)}")

            system_prompt = (
                "你是一位短视频标题专家。根据给定的文案内容，生成以下内容：\n"
                "1. 一个吸引人的短视频标题（15字以内）\n"
                "2. 3-5个关键词\n"
                "3. 3-5个情感词\n"
                "4. 一句钩子句（用于视频开头的引导语，吸引观众继续看）\n\n"
                "请严格按以下JSON格式输出，不要输出其他内容：\n"
                '{"title": "标题内容", "keywords": ["关键词1", "关键词2"], '
                '"emotion_words": ["情感词1", "情感词2"], "hook": "钩子句内容"}'
            )

            user_message = f"文案内容：\n{text}"

            # 优先使用云端模型生成标题（质量更好）
            model_mode = self.settings.SCRIPT_MODEL_MODE
            if model_mode == "cloud":
                result = await self._call_cloud_model(system_prompt, user_message)
            else:
                result = await self._call_local_model(system_prompt, user_message)

            if not result:
                return False, "", [], [], ""

            # 解析模型返回的JSON
            try:
                # 尝试提取JSON部分（模型可能输出多余内容）
                json_match = result
                if "{" in result and "}" in result:
                    start = result.index("{")
                    end = result.rindex("}") + 1
                    json_match = result[start:end]

                data = json.loads(json_match)
                title = data.get("title", "")
                keywords = data.get("keywords", [])
                emotion_words = data.get("emotion_words", [])
                hook = data.get("hook", "")

                logger.info(f"标题生成成功: title={title}")
                return True, title, keywords, emotion_words, hook

            except json.JSONDecodeError as e:
                logger.warning(f"标题结果JSON解析失败: {e}, raw={result[:200]}")
                # 如果JSON解析失败，将整个结果作为标题
                return True, result.strip()[:50], [], [], ""

        except Exception as e:
            logger.error(f"标题生成异常: {e}")
            return False, "", [], [], ""

    async def _call_cloud_model(self, system_prompt: str, user_message: str) -> str:
        """
        调用云端模型（优先OpenAI，其次Claude）

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            模型生成的文本
        """
        # 优先使用OpenAI
        if self.settings.OPENAI_API_KEY:
            return await self._call_openai(system_prompt, user_message)

        # 其次使用Claude
        if self.settings.ANTHROPIC_API_KEY:
            return await self._call_anthropic(system_prompt, user_message)

        logger.warning("未配置任何云端模型API Key，回退到本地模型")
        return await self._call_local_model(system_prompt, user_message)

    async def _call_openai(self, system_prompt: str, user_message: str) -> str:
        """
        调用OpenAI API

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            模型生成的文本
        """
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.settings.OPENAI_API_KEY}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": self.settings.OPENAI_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.8,
                "max_tokens": 2000,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)

            if response.status_code != 200:
                logger.error(f"OpenAI API调用失败: status={response.status_code}, body={response.text[:200]}")
                return ""

            data = response.json()
            result = data["choices"][0]["message"]["content"]
            logger.debug(f"OpenAI调用成功: output_len={len(result)}")
            return result

        except Exception as e:
            logger.error(f"OpenAI调用异常: {e}")
            return ""

    async def _call_anthropic(self, system_prompt: str, user_message: str) -> str:
        """
        调用Anthropic Claude API

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            模型生成的文本
        """
        try:
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": self.settings.ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            }
            payload = {
                "model": self.settings.ANTHROPIC_MODEL,
                "max_tokens": 2000,
                "system": system_prompt,
                "messages": [
                    {"role": "user", "content": user_message},
                ],
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload, headers=headers)

            if response.status_code != 200:
                logger.error(f"Anthropic API调用失败: status={response.status_code}, body={response.text[:200]}")
                return ""

            data = response.json()
            # Claude的返回格式与OpenAI不同
            result = data["content"][0]["text"]
            logger.debug(f"Anthropic调用成功: output_len={len(result)}")
            return result

        except Exception as e:
            logger.error(f"Anthropic调用异常: {e}")
            return ""

    async def _call_local_model(self, system_prompt: str, user_message: str) -> str:
        """
        调用本地Ollama模型

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息

        Returns:
            模型生成的文本
        """
        try:
            url = f"{self.settings.OLLAMA_BASE_URL}/api/chat"
            payload = {
                "model": self.settings.OLLAMA_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "stream": False,
            }

            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(url, json=payload)

            if response.status_code != 200:
                logger.error(f"Ollama调用失败: status={response.status_code}, body={response.text[:200]}")
                return ""

            data = response.json()
            result = data.get("message", {}).get("content", "")
            logger.debug(f"Ollama调用成功: output_len={len(result)}")
            return result

        except httpx.ConnectError:
            logger.error(f"无法连接Ollama服务: {self.settings.OLLAMA_BASE_URL}")
            return ""
        except Exception as e:
            logger.error(f"Ollama调用异常: {e}")
            return ""


# 创建全局服务实例
rewriter_service = RewriterService()
