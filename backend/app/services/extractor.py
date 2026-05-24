"""
文案提取服务
支持从抖音、小红书平台提取视频/笔记文案
使用 requests + re 模拟请求解析
"""

import re
import json
import httpx
from loguru import logger
from typing import Tuple

from app.core.config import get_settings


class ExtractorService:
    """文案提取服务，支持抖音和小红书平台"""

    def __init__(self):
        self.settings = get_settings()

    async def extract_douyin(self, url: str) -> Tuple[bool, str, str, str]:
        """
        从抖音提取视频文案
        使用移动端API + 正则解析

        Args:
            url: 抖音视频链接

        Returns:
            (success, text, title, author) 元组
        """
        try:
            logger.info(f"开始提取抖音文案: {url}")

            # 构造请求头，模拟移动端浏览器
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) "
                    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
                    "Version/16.6 Mobile/15E148 Safari/604.1"
                ),
                "Referer": "https://www.douyin.com/",
                "Cookie": self.settings.DOUYIN_COOKIE or "",
            }

            # 第一步：获取重定向后的真实URL（短链接解析）
            async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
                response = await client.get(url, headers=headers)
                final_url = str(response.url)

            # 从URL中提取视频ID
            video_id = self._extract_douyin_video_id(final_url)
            if not video_id:
                logger.warning(f"无法从URL提取视频ID: {final_url}")
                return False, "", "", "无法提取视频ID"

            # 第二步：请求抖音移动端API获取视频详情
            api_url = f"https://www.douyin.com/aweme/v1/web/aweme/detail/"
            params = {
                "aweme_id": video_id,
                "aid": "6383",
                "cookie_enabled": "true",
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.get(api_url, params=params, headers=headers)

            if resp.status_code != 200:
                logger.error(f"抖音API请求失败: status={resp.status_code}")
                return False, "", "", f"API请求失败: {resp.status_code}"

            # 解析返回的JSON数据
            data = resp.json()
            aweme_detail = data.get("aweme_detail", {})

            if not aweme_detail:
                logger.warning("抖音API返回数据为空，尝试备用解析方式")
                return await self._extract_douyin_fallback(url, headers)

            # 提取文案、标题、作者
            desc = aweme_detail.get("desc", "")
            author_info = aweme_detail.get("author", {})
            author = author_info.get("nickname", "")

            # 尝试从视频字幕中提取更完整的文案
            text = desc
            caption_data = aweme_detail.get("interaction_stickers", [])
            if caption_data:
                # 如果有字幕数据，优先使用字幕内容
                subtitle_text = ""
                for sticker in caption_data:
                    if sticker.get("type") == 0:
                        subtitle_text += sticker.get("text", "")
                if subtitle_text:
                    text = subtitle_text

            # 清理文案中的多余空白和特殊字符
            text = re.sub(r'\s+', ' ', text).strip()

            logger.info(f"抖音文案提取成功: author={author}, text_len={len(text)}")
            return True, text, desc[:50], author

        except httpx.TimeoutException:
            logger.error("抖音文案提取超时")
            return False, "", "", "请求超时"
        except json.JSONDecodeError as e:
            logger.error(f"抖音返回数据解析失败: {e}")
            return False, "", "", f"数据解析失败: {str(e)}"
        except Exception as e:
            logger.error(f"抖音文案提取异常: {e}")
            return False, "", "", f"提取失败: {str(e)}"

    async def _extract_douyin_fallback(self, url: str, headers: dict) -> Tuple[bool, str, str, str]:
        """
        抖音文案提取的备用方案
        从页面HTML中用正则提取文案

        Args:
            url: 抖音视频链接
            headers: 请求头

        Returns:
            (success, text, title, author) 元组
        """
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
                response = await client.get(url, headers=headers)
                html = response.text

            # 从HTML中提取渲染数据（抖音在页面中嵌入了SSR数据）
            pattern = r'<script\s+id="RENDER_DATA"\s+type="application/json">([^<]+)</script>'
            match = re.search(pattern, html)
            if match:
                # URL解码后解析JSON
                from urllib.parse import unquote
                render_data = json.loads(unquote(match.group(1)))
                # 从渲染数据中提取文案
                desc = render_data.get("desc", "")
                author = render_data.get("author", {}).get("nickname", "")
                return True, desc, desc[:50], author

            # 尝试从meta标签提取描述
            desc_match = re.search(
                r'<meta\s+name="description"\s+content="([^"]+)"',
                html
            )
            if desc_match:
                text = desc_match.group(1)
                return True, text, text[:50], ""

            return False, "", "", "备用方案也无法提取文案"

        except Exception as e:
            logger.error(f"抖音备用提取方案失败: {e}")
            return False, "", "", f"备用方案失败: {str(e)}"

    def _extract_douyin_video_id(self, url: str) -> str:
        """
        从抖音URL中提取视频ID
        支持多种URL格式

        Args:
            url: 抖音视频URL

        Returns:
            视频ID字符串
        """
        # 匹配 /video/7xxxxxx 格式
        match = re.search(r'/video/(\d+)', url)
        if match:
            return match.group(1)

        # 匹配 modal_id=7xxxxxx 格式
        match = re.search(r'modal_id=(\d+)', url)
        if match:
            return match.group(1)

        return ""

    async def extract_xiaohongshu(self, url: str) -> Tuple[bool, str, str, str]:
        """
        从小红书提取笔记文案
        使用Web API提取

        Args:
            url: 小红书笔记链接

        Returns:
            (success, text, title, author) 元组
        """
        try:
            logger.info(f"开始提取小红书文案: {url}")

            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                "Referer": "https://www.xiaohongshu.com/",
                "Cookie": self.settings.XIAOHONGSHU_COOKIE or "",
            }

            async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
                response = await client.get(url, headers=headers)
                html = response.text

            # 从HTML中提取笔记数据
            # 小红书在页面中嵌入了SSR数据
            pattern = r'window\.__INITIAL_STATE__\s*=\s*({.+?})\s*</script>'
            match = re.search(pattern, html, re.DOTALL)

            if match:
                try:
                    # 清理JSON中的undefined等非标准值
                    json_str = match.group(1)
                    json_str = re.sub(r'undefined', 'null', json_str)
                    data = json.loads(json_str)

                    # 从初始状态中提取笔记详情
                    note_data = data.get("note", {}).get("noteDetailMap", {})
                    # 获取第一个笔记数据
                    for note_id, note_info in note_data.items():
                        note = note_info.get("note", {})
                        title = note.get("title", "")
                        desc = note.get("desc", "")
                        author = note.get("user", {}).get("nickname", "")

                        # 合并标题和描述作为完整文案
                        text = f"{title}\n{desc}".strip()
                        text = re.sub(r'\s+', ' ', text).strip()

                        logger.info(f"小红书文案提取成功: author={author}, text_len={len(text)}")
                        return True, text, title, author

                except json.JSONDecodeError as e:
                    logger.warning(f"小红书SSR数据解析失败: {e}")

            # 备用方案：从meta标签提取
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', html)
            desc_match = re.search(
                r'<meta\s+name="description"\s+content="([^"]+)"',
                html
            )

            title = title_match.group(1).strip() if title_match else ""
            desc = desc_match.group(1).strip() if desc_match else ""

            if desc:
                text = f"{title}\n{desc}".strip()
                logger.info(f"小红书文案提取成功(备用方案): text_len={len(text)}")
                return True, text, title, ""

            logger.warning("小红书文案提取失败：无法从页面获取数据")
            return False, "", "", "无法从页面获取数据"

        except httpx.TimeoutException:
            logger.error("小红书文案提取超时")
            return False, "", "", "请求超时"
        except Exception as e:
            logger.error(f"小红书文案提取异常: {e}")
            return False, "", "", f"提取失败: {str(e)}"


# 创建全局服务实例
extractor_service = ExtractorService()
