"""
多平台发布服务
支持抖音、小红书、B站三个平台的视频发布
"""

import os
import json
import httpx
from loguru import logger
from typing import List, Dict, Tuple
from datetime import datetime

from app.core.config import get_settings


class PublisherService:
    """多平台发布服务"""

    def __init__(self):
        self.settings = get_settings()

    async def publish_to_douyin(
        self, video_path: str, title: str, cover_path: str
    ) -> Tuple[bool, str, str]:
        """
        发布视频到抖音
        使用抖音开放平台API

        Args:
            video_path: 视频文件路径
            title: 视频标题
            cover_path: 封面图路径

        Returns:
            (success, post_id, message) 元组
        """
        try:
            logger.info(f"开始发布到抖音: title={title}")

            if not self.settings.DOUYIN_COOKIE:
                return False, "", "未配置抖音Cookie，无法发布"

            # 验证文件存在
            if not os.path.exists(video_path):
                return False, "", f"视频文件不存在: {video_path}"

            # ===== 抖音发布流程 =====
            # 第一步：上传视频
            upload_url = "https://creator.douyin.com/aweme/v1/creator/upload/"
            headers = {
                "Cookie": self.settings.DOUYIN_COOKIE,
                "Referer": "https://creator.douyin.com/",
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            }

            # 读取视频文件
            import aiofiles
            async with aiofiles.open(video_path, "rb") as f:
                video_content = await f.read()

            files = {
                "video": (os.path.basename(video_path), video_content, "video/mp4"),
            }

            async with httpx.AsyncClient(timeout=300.0) as client:
                upload_resp = await client.post(upload_url, files=files, headers=headers)

            if upload_resp.status_code != 200:
                logger.error(f"抖音视频上传失败: status={upload_resp.status_code}")
                return False, "", f"视频上传失败: HTTP {upload_resp.status_code}"

            upload_data = upload_resp.json()
            video_id = upload_data.get("data", {}).get("video", {}).get("video_id", "")

            if not video_id:
                logger.error(f"抖音上传未获取video_id: {upload_data}")
                return False, "", "上传失败：未获取视频ID"

            # 第二步：发布视频
            publish_url = "https://creator.douyin.com/aweme/v1/creator/item/create/"
            publish_data = {
                "video_id": video_id,
                "text": title,
                "cover_tsp": 0.0,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                publish_resp = await client.post(
                    publish_url, json=publish_data, headers=headers
                )

            if publish_resp.status_code == 200:
                result = publish_resp.json()
                post_id = result.get("data", {}).get("item_id", "")
                logger.info(f"抖音发布成功: post_id={post_id}")
                return True, post_id, "抖音发布成功"
            else:
                logger.error(f"抖音发布失败: status={publish_resp.status_code}")
                return False, "", f"发布失败: HTTP {publish_resp.status_code}"

        except Exception as e:
            logger.error(f"抖音发布异常: {e}")
            return False, "", f"发布异常: {str(e)}"

    async def publish_to_xiaohongshu(
        self, video_path: str, title: str, cover_path: str
    ) -> Tuple[bool, str, str]:
        """
        发布视频到小红书
        使用小红书Web API模拟发布

        Args:
            video_path: 视频文件路径
            title: 视频标题
            cover_path: 封面图路径

        Returns:
            (success, post_id, message) 元组
        """
        try:
            logger.info(f"开始发布到小红书: title={title}")

            if not self.settings.XIAOHONGSHU_COOKIE:
                return False, "", "未配置小红书Cookie，无法发布"

            if not os.path.exists(video_path):
                return False, "", f"视频文件不存在: {video_path}"

            headers = {
                "Cookie": self.settings.XIAOHONGSHU_COOKIE,
                "Referer": "https://creator.xiaohongshu.com/",
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                "Content-Type": "application/json",
            }

            # 第一步：获取上传凭证
            ticket_url = "https://creator.xiaohongshu.com/api/media/v1/upload/web/credential"
            async with httpx.AsyncClient(timeout=30.0) as client:
                ticket_resp = await client.get(ticket_url, headers=headers)

            if ticket_resp.status_code != 200:
                logger.error(f"小红书获取上传凭证失败: status={ticket_resp.status_code}")
                return False, "", "获取上传凭证失败"

            ticket_data = ticket_resp.json()

            # 第二步：上传视频文件
            # 注意：小红书的上传流程较复杂，此处简化处理
            import aiofiles
            async with aiofiles.open(video_path, "rb") as f:
                video_content = await f.read()

            upload_url = ticket_data.get("data", {}).get("upload_url", "")
            if upload_url:
                async with httpx.AsyncClient(timeout=300.0) as client:
                    upload_resp = await client.put(upload_url, content=video_content)

                if upload_resp.status_code != 200:
                    logger.error(f"小红书视频上传失败: status={upload_resp.status_code}")
                    return False, "", "视频上传失败"

            # 第三步：创建笔记
            create_url = "https://creator.xiaohongshu.com/api/note/v1/create"
            note_data = {
                "title": title,
                "desc": title,
                "type": "video",
                "video_info": {},
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                create_resp = await client.post(create_url, json=note_data, headers=headers)

            if create_resp.status_code == 200:
                result = create_resp.json()
                post_id = result.get("data", {}).get("note_id", "")
                logger.info(f"小红书发布成功: post_id={post_id}")
                return True, post_id, "小红书发布成功"
            else:
                logger.error(f"小红书发布失败: status={create_resp.status_code}")
                return False, "", f"发布失败: HTTP {create_resp.status_code}"

        except Exception as e:
            logger.error(f"小红书发布异常: {e}")
            return False, "", f"发布异常: {str(e)}"

    async def publish_to_bilibili(
        self, video_path: str, title: str, cover_path: str
    ) -> Tuple[bool, str, str]:
        """
        发布视频到B站
        使用B站API

        Args:
            video_path: 视频文件路径
            title: 视频标题
            cover_path: 封面图路径

        Returns:
            (success, post_id, message) 元组
        """
        try:
            logger.info(f"开始发布到B站: title={title}")

            if not self.settings.BILIBILI_SESSDATA or not self.settings.BILIBILI_BILI_JCT:
                return False, "", "未配置B站登录凭证，无法发布"

            if not os.path.exists(video_path):
                return False, "", f"视频文件不存在: {video_path}"

            # B站API通用参数
            common_params = {
                "csrf": self.settings.BILIBILI_BILI_JCT,
            }
            headers = {
                "Cookie": f"SESSDATA={self.settings.BILIBILI_SESSDATA}",
                "Referer": "https://member.bilibili.com/",
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            }

            # 第一步：预上传，获取上传信息
            preupload_url = "https://member.bilibili.com/preupload"
            async with httpx.AsyncClient(timeout=30.0) as client:
                pre_resp = await client.get(preupload_url, params=common_params, headers=headers)

            if pre_resp.status_code != 200:
                logger.error(f"B站预上传失败: status={pre_resp.status_code}")
                return False, "", "预上传失败"

            pre_data = pre_resp.json()

            # 第二步：分片上传视频
            import aiofiles
            async with aiofiles.open(video_path, "rb") as f:
                video_content = await f.read()

            upload_url = pre_data.get("upos_uri", "")
            if upload_url:
                upload_url = f"https:{upload_url}" if upload_url.startswith("//") else upload_url

                chunk_size = 4 * 1024 * 1024  # 4MB per chunk
                total_chunks = (len(video_content) + chunk_size - 1) // chunk_size

                for chunk_idx in range(total_chunks):
                    chunk_data = video_content[chunk_idx * chunk_size : (chunk_idx + 1) * chunk_size]
                    chunk_params = {
                        **common_params,
                        "chunk": chunk_idx,
                        "chunks": total_chunks,
                        "size": len(chunk_data),
                    }

                    async with httpx.AsyncClient(timeout=300.0) as client:
                        chunk_resp = await client.put(
                            upload_url,
                            content=chunk_data,
                            params=chunk_params,
                            headers=headers,
                        )

                    if chunk_resp.status_code != 200:
                        logger.warning(f"B站分片上传警告: chunk={chunk_idx}, status={chunk_resp.status_code}")

            # 第三步：提交投稿
            submit_url = "https://member.bilibili.com/x/vu/web/add"
            submit_data = {
                "copyright": 1,  # 自制
                "videos": [{
                    "filename": os.path.basename(video_path).split(".")[0],
                    "title": title,
                    "desc": "",
                }],
                "source": "",
                "tid": 122,  # 分区ID，122为野生技术协会
                "cover": cover_path,
                "title": title,
                "tag": "短视频,AI,科技",
                "desc_format_id": 0,
                "desc": title,
                "dynamic": "",
                "subtitle": {"open": 0, "lan": ""},
                "csrf": self.settings.BILIBILI_BILI_JCT,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                submit_resp = await client.post(
                    submit_url, json=submit_data, params=common_params, headers=headers
                )

            if submit_resp.status_code == 200:
                result = submit_resp.json()
                bvid = result.get("data", {}).get("bvid", "")
                logger.info(f"B站发布成功: bvid={bvid}")
                return True, bvid, "B站发布成功"
            else:
                logger.error(f"B站发布失败: status={submit_resp.status_code}")
                return False, "", f"发布失败: HTTP {submit_resp.status_code}"

        except Exception as e:
            logger.error(f"B站发布异常: {e}")
            return False, "", f"发布异常: {str(e)}"

    async def publish_multi_platform(
        self, video_path: str, title: str, cover_path: str, platforms: List[str]
    ) -> List[Dict]:
        """
        一键多平台发布

        Args:
            video_path: 视频文件路径
            title: 视频标题
            cover_path: 封面图路径
            platforms: 平台列表 ["douyin", "xiaohongshu", "bilibili"]

        Returns:
            各平台发布结果列表
        """
        results = []

        for platform in platforms:
            logger.info(f"发布到 {platform}...")

            if platform == "douyin":
                success, post_id, message = await self.publish_to_douyin(
                    video_path, title, cover_path
                )
            elif platform == "xiaohongshu":
                success, post_id, message = await self.publish_to_xiaohongshu(
                    video_path, title, cover_path
                )
            elif platform == "bilibili":
                success, post_id, message = await self.publish_to_bilibili(
                    video_path, title, cover_path
                )
            else:
                success, post_id, message = False, "", f"不支持的平台: {platform}"

            results.append({
                "platform": platform,
                "success": success,
                "post_id": post_id,
                "message": message,
            })

        return results

    def get_bound_accounts(self) -> List[Dict]:
        """
        获取已绑定的平台账号信息

        Returns:
            账号信息列表
        """
        accounts = [
            {
                "platform": "douyin",
                "username": "",
                "is_bound": bool(self.settings.DOUYIN_COOKIE),
            },
            {
                "platform": "xiaohongshu",
                "username": "",
                "is_bound": bool(self.settings.XIAOHONGSHU_COOKIE),
            },
            {
                "platform": "bilibili",
                "username": "",
                "is_bound": bool(self.settings.BILIBILI_SESSDATA),
            },
        ]
        return accounts


# 创建全局服务实例
publisher_service = PublisherService()
