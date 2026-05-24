"""
Pexels素材搜索服务
调用Pexels API搜索视频/图片素材
用于视频混剪时自动匹配背景视频
"""

import os
import httpx
from loguru import logger
from typing import List, Dict, Tuple

from app.core.config import get_settings


class PexelsService:
    """Pexels素材搜索服务"""

    def __init__(self):
        self.settings = get_settings()

    async def search_videos(
        self, keyword: str, per_page: int = 5
    ) -> Tuple[bool, List[Dict], str]:
        """
        搜索视频素材

        Args:
            keyword: 搜索关键词
            per_page: 每页返回数量

        Returns:
            (success, video_list, message) 元组
        """
        try:
            if not self.settings.PEXELS_API_KEY:
                return False, [], "未配置Pexels API Key"

            logger.info(f"搜索Pexels视频素材: keyword={keyword}")

            url = "https://api.pexels.com/videos/search"
            headers = {
                "Authorization": self.settings.PEXELS_API_KEY,
            }
            params = {
                "query": keyword,
                "per_page": per_page,
                "orientation": "portrait",  # 竖屏，适合短视频
                "size": "medium",
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params, headers=headers)

            if response.status_code != 200:
                logger.error(f"Pexels API调用失败: status={response.status_code}")
                return False, [], f"Pexels API调用失败: HTTP {response.status_code}"

            data = response.json()
            videos = data.get("videos", [])

            # 提取视频信息
            video_list = []
            for video in videos:
                # 获取最高质量的视频文件
                video_files = video.get("video_files", [])
                best_file = None
                for vf in video_files:
                    if vf.get("quality") == "hd":
                        best_file = vf
                        break

                if not best_file and video_files:
                    best_file = video_files[0]

                if best_file:
                    video_list.append({
                        "id": video.get("id"),
                        "url": best_file.get("link", ""),
                        "duration": video.get("duration", 0),
                        "image": video.get("image", ""),
                        "width": video.get("width", 0),
                        "height": video.get("height", 0),
                        "user": video.get("user", {}).get("name", ""),
                    })

            logger.info(f"Pexels搜索完成: keyword={keyword}, found={len(video_list)}")
            return True, video_list, f"找到 {len(video_list)} 个视频素材"

        except Exception as e:
            logger.error(f"Pexels搜索异常: {e}")
            return False, [], f"搜索失败: {str(e)}"

    async def search_photos(
        self, keyword: str, per_page: int = 5
    ) -> Tuple[bool, List[Dict], str]:
        """
        搜索图片素材

        Args:
            keyword: 搜索关键词
            per_page: 每页返回数量

        Returns:
            (success, photo_list, message) 元组
        """
        try:
            if not self.settings.PEXELS_API_KEY:
                return False, [], "未配置Pexels API Key"

            logger.info(f"搜索Pexels图片素材: keyword={keyword}")

            url = "https://api.pexels.com/v1/search"
            headers = {
                "Authorization": self.settings.PEXELS_API_KEY,
            }
            params = {
                "query": keyword,
                "per_page": per_page,
                "orientation": "portrait",
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params, headers=headers)

            if response.status_code != 200:
                logger.error(f"Pexels图片搜索失败: status={response.status_code}")
                return False, [], f"Pexels API调用失败: HTTP {response.status_code}"

            data = response.json()
            photos = data.get("photos", [])

            photo_list = []
            for photo in photos:
                photo_list.append({
                    "id": photo.get("id"),
                    "url": photo.get("src", {}).get("original", ""),
                    "medium_url": photo.get("src", {}).get("medium", ""),
                    "width": photo.get("width", 0),
                    "height": photo.get("height", 0),
                    "alt": photo.get("alt", ""),
                    "photographer": photo.get("photographer", ""),
                })

            logger.info(f"Pexels图片搜索完成: keyword={keyword}, found={len(photo_list)}")
            return True, photo_list, f"找到 {len(photo_list)} 个图片素材"

        except Exception as e:
            logger.error(f"Pexels图片搜索异常: {e}")
            return False, [], f"搜索失败: {str(e)}"


# 创建全局服务实例
pexels_service = PexelsService()
