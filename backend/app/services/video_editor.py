"""
视频混剪服务
使用moviepy合成视频：人脸视频+背景视频+字幕+背景音乐
自动从Pexels搜索匹配关键词的背景视频
"""

import os
import re
import json
import aiofiles
import httpx
from loguru import logger
from typing import List, Dict, Tuple, Optional
from datetime import datetime

from app.core.config import get_settings
from app.services.pexels import pexels_service


class VideoEditorService:
    """视频混剪服务"""

    def __init__(self):
        self.settings = get_settings()
        os.makedirs(self.settings.OUTPUT_DIR, exist_ok=True)
        os.makedirs(self.settings.MUSIC_DIR, exist_ok=True)
        # 初始化背景音乐分类
        self._init_music_dir()

    def _init_music_dir(self):
        """初始化背景音乐目录和示例数据"""
        music_meta_path = os.path.join(self.settings.MUSIC_DIR, "music_meta.json")
        if not os.path.exists(music_meta_path):
            # 创建默认背景音乐元数据
            default_music = [
                {"id": "tech_01", "name": "科技未来", "category": "tech", "file": "tech_01.mp3", "duration": 60},
                {"id": "tech_02", "name": "数字脉冲", "category": "tech", "file": "tech_02.mp3", "duration": 45},
                {"id": "tech_03", "name": "代码之韵", "category": "tech", "file": "tech_03.mp3", "duration": 50},
                {"id": "emotional_01", "name": "温暖如初", "category": "emotional", "file": "emotional_01.mp3", "duration": 55},
                {"id": "emotional_02", "name": "思念的河", "category": "emotional", "file": "emotional_02.mp3", "duration": 48},
                {"id": "emotional_03", "name": "月光信笺", "category": "emotional", "file": "emotional_03.mp3", "duration": 52},
                {"id": "suspense_01", "name": "暗影追踪", "category": "suspense", "file": "suspense_01.mp3", "duration": 40},
                {"id": "suspense_02", "name": "谜之序章", "category": "suspense", "file": "suspense_02.mp3", "duration": 35},
                {"id": "suspense_03", "name": "午夜钟声", "category": "suspense", "file": "suspense_03.mp3", "duration": 45},
            ]
            with open(music_meta_path, "w", encoding="utf-8") as f:
                json.dump({"music_list": default_music}, f, ensure_ascii=False, indent=2)

    async def mix_video(
        self, script: str, audio_path: str, face_video_path: str, style: str
    ) -> Tuple[bool, str, float, str]:
        """
        混剪视频
        流程：提取关键词 → 搜索背景素材 → 下载素材 → 合成视频

        Args:
            script: 文案内容，用于匹配背景素材关键词
            audio_path: 音频文件路径
            face_video_path: 数字人视频文件路径
            style: 视频风格 (tech/emotional/suspense)

        Returns:
            (success, output_path, duration, message) 元组
        """
        try:
            logger.info(f"开始视频混剪: style={style}")

            # 验证输入文件
            if not os.path.exists(audio_path):
                return False, "", 0.0, f"音频文件不存在: {audio_path}"
            if not os.path.exists(face_video_path):
                return False, "", 0.0, f"数字人视频不存在: {face_video_path}"

            # 第一步：从文案中提取关键词
            keywords = self._extract_keywords(script)
            logger.info(f"提取关键词: {keywords}")

            # 第二步：从Pexels搜索匹配的背景视频
            background_videos = []
            for keyword in keywords[:3]:  # 最多搜索3个关键词
                success, videos, _ = await pexels_service.search_videos(keyword, per_page=2)
                if success and videos:
                    background_videos.extend(videos)

            # 第三步：下载背景视频
            bg_video_paths = []
            for video in background_videos[:3]:  # 最多使用3个背景视频
                video_url = video.get("url", "")
                if video_url:
                    bg_path = await self._download_video(video_url, video.get("id", "unknown"))
                    if bg_path:
                        bg_video_paths.append(bg_path)

            # 第四步：选择背景音乐
            music_path = self._select_music(style)

            # 第五步：使用moviepy合成视频
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.settings.OUTPUT_DIR, f"mixed_{timestamp}.mp4")

            success, duration, message = self._compose_video(
                face_video_path=face_video_path,
                background_videos=bg_video_paths,
                audio_path=audio_path,
                music_path=music_path,
                script=script,
                style=style,
                output_path=output_path,
            )

            if success:
                logger.info(f"视频混剪成功: path={output_path}, duration={duration:.1f}s")
                return True, output_path, duration, message
            else:
                return False, "", 0.0, message

        except Exception as e:
            logger.error(f"视频混剪异常: {e}")
            return False, "", 0.0, f"混剪失败: {str(e)}"

    def _extract_keywords(self, text: str) -> List[str]:
        """
        从文案中提取关键词
        简单实现：分词后取长度>=2的词，去除常见停用词

        Args:
            text: 文案内容

        Returns:
            关键词列表
        """
        # 常见停用词
        stop_words = {
            "的", "了", "是", "在", "我", "有", "和", "就", "不", "人",
            "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
            "你", "会", "着", "没有", "看", "好", "自己", "这", "他", "她",
            "它", "们", "那", "些", "什么", "怎么", "为什么", "可以", "能",
            "但是", "因为", "所以", "如果", "虽然", "而且", "或者", "还是",
        }

        # 简单中文分词（按标点和空格分割，取2-4字的片段）
        # 这里使用简单的正则方式，生产环境建议用jieba分词
        segments = re.findall(r'[\u4e00-\u9fff]{2,4}', text)
        keywords = []
        for seg in segments:
            if seg not in stop_words and seg not in keywords:
                keywords.append(seg)

        # 同时提取英文关键词
        en_words = re.findall(r'[a-zA-Z]{3,}', text)
        for word in en_words:
            if word.lower() not in keywords:
                keywords.append(word.lower())

        return keywords[:5]  # 最多返回5个关键词

    async def _download_video(self, url: str, video_id: str) -> Optional[str]:
        """
        下载视频文件到本地

        Args:
            url: 视频下载链接
            video_id: 视频ID

        Returns:
            本地文件路径，失败返回None
        """
        try:
            output_path = os.path.join(self.settings.OUTPUT_DIR, f"bg_{video_id}.mp4")

            # 如果已下载过则直接返回
            if os.path.exists(output_path):
                return output_path

            async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
                response = await client.get(url)

            if response.status_code == 200:
                async with aiofiles.open(output_path, "wb") as f:
                    await f.write(response.content)
                logger.info(f"背景视频下载成功: {output_path}")
                return output_path
            else:
                logger.warning(f"背景视频下载失败: status={response.status_code}")
                return None

        except Exception as e:
            logger.warning(f"背景视频下载异常: {e}")
            return None

    def _select_music(self, style: str) -> Optional[str]:
        """
        根据风格选择背景音乐文件路径

        Args:
            style: 视频风格

        Returns:
            音乐文件路径，不存在返回None
        """
        try:
            music_meta_path = os.path.join(self.settings.MUSIC_DIR, "music_meta.json")
            with open(music_meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

            music_list = meta.get("music_list", [])
            # 筛选对应风格的音乐
            style_music = [m for m in music_list if m.get("category") == style]

            if style_music:
                # 选择第一个匹配的音乐
                music_file = style_music[0].get("file", "")
                music_path = os.path.join(self.settings.MUSIC_DIR, music_file)
                if os.path.exists(music_path):
                    return music_path

            return None

        except Exception as e:
            logger.warning(f"选择背景音乐失败: {e}")
            return None

    def _compose_video(
        self,
        face_video_path: str,
        background_videos: List[str],
        audio_path: str,
        music_path: Optional[str],
        script: str,
        style: str,
        output_path: str,
    ) -> Tuple[bool, float, str]:
        """
        使用moviepy合成视频
        合成流程：背景视频 → 人脸视频叠加 → 字幕 → 背景音乐 → 输出

        Args:
            face_video_path: 人脸视频路径
            background_videos: 背景视频路径列表
            audio_path: 旁白音频路径
            music_path: 背景音乐路径
            script: 文案内容（用于生成字幕）
            style: 视频风格
            output_path: 输出路径

        Returns:
            (success, duration, message) 元组
        """
        try:
            from moviepy.editor import (
                VideoFileClip, AudioFileClip, CompositeVideoClip,
                CompositeAudioClip, TextClip, concatenate_videoclips,
                ColorClip
            )

            # 加载人脸视频（获取时长作为总时长）
            face_clip = VideoFileClip(face_video_path)
            target_duration = face_clip.duration
            target_size = (1080, 1920)  # 竖屏9:16

            # 处理背景视频
            if background_videos:
                # 拼接多个背景视频
                bg_clips = []
                for bg_path in background_videos:
                    if os.path.exists(bg_path):
                        clip = VideoFileClip(bg_path)
                        # 调整背景视频尺寸为全屏
                        clip = clip.resize(target_size)
                        bg_clips.append(clip)

                if bg_clips:
                    # 循环/截取背景视频至目标时长
                    bg_clip = concatenate_videoclips(bg_clips)
                    if bg_clip.duration < target_duration:
                        # 循环播放
                        bg_clip = bg_clip.loop(duration=target_duration)
                    else:
                        bg_clip = bg_clip.subclip(0, target_duration)
                else:
                    bg_clip = ColorClip(size=target_size, color=(0, 0, 0), duration=target_duration)
            else:
                # 没有背景视频，使用纯色背景
                style_colors = {
                    "tech": (10, 15, 30),
                    "emotional": (30, 15, 20),
                    "suspense": (5, 5, 15),
                }
                bg_color = style_colors.get(style, (0, 0, 0))
                bg_clip = ColorClip(size=target_size, color=bg_color, duration=target_duration)

            # 调整人脸视频尺寸和位置（放在画面下方1/3区域）
            face_height = int(target_size[1] * 0.4)
            face_width = int(target_size[0] * 0.5)
            face_clip = face_clip.resize((face_width, face_height))
            face_x = (target_size[0] - face_width) // 2
            face_y = target_size[1] - face_height - 50
            face_clip = face_clip.set_position((face_x, face_y))

            # 合成视频：背景 + 人脸
            final_clip = CompositeVideoClip([bg_clip, face_clip], size=target_size)
            final_clip = final_clip.set_duration(target_duration)

            # 添加字幕
            subtitle_clips = self._create_subtitles(script, target_duration, target_size)
            if subtitle_clips:
                final_clip = CompositeVideoClip(
                    [final_clip] + subtitle_clips, size=target_size
                )
                final_clip = final_clip.set_duration(target_duration)

            # 处理音频
            audio_clips = []

            # 添加旁白音频
            if os.path.exists(audio_path):
                narration_audio = AudioFileClip(audio_path)
                audio_clips.append(narration_audio)

            # 添加背景音乐（降低音量）
            if music_path and os.path.exists(music_path):
                bg_audio = AudioFileClip(music_path)
                bg_audio = bg_audio.volumex(0.2)  # 背景音乐音量降低到20%
                if bg_audio.duration < target_duration:
                    bg_audio = bg_audio.loop(duration=target_duration)
                else:
                    bg_audio = bg_audio.subclip(0, target_duration)
                audio_clips.append(bg_audio)

            if audio_clips:
                final_audio = CompositeAudioClip(audio_clips)
                final_clip = final_clip.set_audio(final_audio)

            # 渲染输出视频
            final_clip.write_videofile(
                output_path,
                fps=30,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile=os.path.join(self.settings.OUTPUT_DIR, "temp_audio.m4a"),
                remove_temp=True,
                logger=None,  # 禁用moviepy默认日志
            )

            # 清理资源
            face_clip.close()
            bg_clip.close()

            duration = target_duration
            return True, duration, "视频合成成功"

        except ImportError:
            logger.error("moviepy未安装，无法合成视频")
            return False, 0.0, "moviepy未安装"
        except Exception as e:
            logger.error(f"视频合成异常: {e}")
            return False, 0.0, f"视频合成失败: {str(e)}"

    def _create_subtitles(self, script: str, duration: float, video_size: tuple) -> list:
        """
        根据文案内容创建字幕片段

        Args:
            script: 文案内容
            duration: 视频总时长
            video_size: 视频尺寸 (width, height)

        Returns:
            字幕片段列表
        """
        try:
            from moviepy.editor import TextClip

            subtitle_clips = []

            # 将文案按句号/问号/感叹号分段
            sentences = re.split(r'[。？！\n]', script)
            sentences = [s.strip() for s in sentences if s.strip()]

            if not sentences:
                return subtitle_clips

            # 计算每段字幕的显示时间
            total_chars = sum(len(s) for s in sentences)
            if total_chars == 0:
                return subtitle_clips

            char_duration = duration / total_chars  # 每个字的平均显示时间

            current_time = 0
            for sentence in sentences:
                sentence_duration = len(sentence) * char_duration

                try:
                    txt_clip = TextClip(
                        sentence,
                        fontsize=36,
                        color="white",
                        font="SimHei",  # 中文字体
                        size=(video_size[0] - 100, None),
                        method="caption",
                    )
                    txt_clip = txt_clip.set_position(("center", video_size[1] * 0.65))
                    txt_clip = txt_clip.set_start(current_time)
                    txt_clip = txt_clip.set_duration(sentence_duration)
                    subtitle_clips.append(txt_clip)
                except Exception as e:
                    logger.warning(f"创建字幕片段失败: {e}")

                current_time += sentence_duration

            return subtitle_clips

        except Exception as e:
            logger.warning(f"创建字幕失败: {e}")
            return []

    def get_music_list(self, category: str) -> Tuple[bool, list, str]:
        """
        获取背景音乐列表

        Args:
            category: 音乐分类 (tech/emotional/suspense)

        Returns:
            (success, music_list, category) 元组
        """
        try:
            music_meta_path = os.path.join(self.settings.MUSIC_DIR, "music_meta.json")
            with open(music_meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)

            music_list = meta.get("music_list", [])
            if category:
                music_list = [m for m in music_list if m.get("category") == category]

            return True, music_list, category

        except Exception as e:
            logger.error(f"获取音乐列表失败: {e}")
            return False, [], category


# 创建全局服务实例
video_editor_service = VideoEditorService()
