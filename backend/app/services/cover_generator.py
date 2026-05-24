"""
封面图生成服务
使用Pillow生成带标题、关键词标签、风格化设计的封面图
"""

import os
import math
from loguru import logger
from typing import List, Tuple, Optional
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from app.core.config import get_settings


class CoverGeneratorService:
    """封面图生成服务"""

    # 各风格对应的配色方案
    STYLE_COLORS = {
        "tech": {
            "bg_gradient": [(10, 20, 50), (20, 50, 100)],  # 深蓝渐变
            "title_color": (255, 255, 255),
            "tag_bg": (30, 120, 220),
            "tag_text": (255, 255, 255),
            "accent": (0, 200, 255),
            "overlay": (0, 10, 30, 180),
        },
        "emotional": {
            "bg_gradient": [(60, 20, 40), (120, 40, 60)],  # 暖色渐变
            "title_color": (255, 240, 245),
            "tag_bg": (200, 80, 100),
            "tag_text": (255, 255, 255),
            "accent": (255, 180, 200),
            "overlay": (40, 10, 20, 180),
        },
        "suspense": {
            "bg_gradient": [(10, 10, 15), (30, 20, 40)],  # 暗黑渐变
            "title_color": (230, 230, 240),
            "tag_bg": (120, 50, 150),
            "tag_text": (255, 255, 255),
            "accent": (180, 100, 255),
            "overlay": (5, 5, 10, 200),
        },
    }

    def __init__(self):
        self.settings = get_settings()
        os.makedirs(self.settings.OUTPUT_DIR, exist_ok=True)
        # 尝试加载中文字体
        self._font_path = self._find_chinese_font()

    def _find_chinese_font(self) -> Optional[str]:
        """
        查找系统中可用的中文字体

        Returns:
            字体文件路径，未找到返回None
        """
        # 常见的中文字体路径
        font_paths = [
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/PingFang.ttc",  # macOS
            "/System/Library/Fonts/STHeiti Medium.ttc",  # macOS
            "C:\\Windows\\Fonts\\msyh.ttc",  # Windows 微软雅黑
            "C:\\Windows\\Fonts\\simhei.ttf",  # Windows 黑体
        ]

        for path in font_paths:
            if os.path.exists(path):
                logger.info(f"找到中文字体: {path}")
                return path

        logger.warning("未找到中文字体，封面图将使用默认字体")
        return None

    def generate_cover(
        self, title: str, keywords: List[str], style: str
    ) -> Tuple[bool, str, str]:
        """
        生成封面图

        Args:
            title: 视频标题
            keywords: 关键词列表
            style: 封面风格 (tech/emotional/suspense)

        Returns:
            (success, cover_path, message) 元组
        """
        try:
            logger.info(f"开始生成封面图: title={title}, style={style}")

            # 封面尺寸：竖屏9:16
            width, height = 1080, 1920

            # 获取风格配色
            colors = self.STYLE_COLORS.get(style, self.STYLE_COLORS["tech"])

            # 创建背景渐变
            img = self._create_gradient(width, height, colors["bg_gradient"])

            # 添加装饰元素
            draw = ImageDraw.Draw(img)

            # 添加半透明覆盖层增加深度
            overlay = Image.new("RGBA", (width, height), colors["overlay"])
            img = Image.alpha_composite(img.convert("RGBA"), overlay)
            draw = ImageDraw.Draw(img)

            # 加载字体
            font_title = self._load_font(72, bold=True)
            font_keyword = self._load_font(36)
            font_accent = self._load_font(28)

            # 绘制标题（自动换行）
            title_y = height * 0.3
            self._draw_wrapped_text(
                draw, title, font_title,
                x=80, y=int(title_y),
                max_width=width - 160,
                fill=colors["title_color"],
                line_spacing=20,
            )

            # 绘制关键词标签
            tag_y = height * 0.65
            tag_x = 80
            for keyword in keywords[:5]:  # 最多显示5个标签
                tag_width = self._draw_tag(
                    draw, keyword, font_keyword,
                    x=tag_x, y=int(tag_y),
                    bg_color=colors["tag_bg"],
                    text_color=colors["tag_text"],
                )
                tag_x += tag_width + 20
                # 换行判断
                if tag_x > width - 200:
                    tag_x = 80
                    tag_y += 60

            # 添加装饰线条
            accent_color = colors["accent"]
            # 顶部装饰线
            draw.line([(60, 120), (width - 60, 120)], fill=accent_color, width=3)
            # 底部装饰线
            draw.line([(60, height - 120), (width - 60, height - 120)], fill=accent_color, width=3)

            # 添加角落装饰
            self._draw_corner_decorations(draw, width, height, accent_color)

            # 添加底部水印
            watermark = f"AI智能体 · {style.upper()}"
            watermark_bbox = draw.textbbox((0, 0), watermark, font=font_accent)
            wm_width = watermark_bbox[2] - watermark_bbox[0]
            draw.text(
                ((width - wm_width) // 2, height - 100),
                watermark,
                fill=(*accent_color, 150),
                font=font_accent,
            )

            # 保存封面图
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(
                self.settings.OUTPUT_DIR, f"cover_{style}_{timestamp}.png"
            )

            # 转回RGB模式保存PNG
            img.convert("RGB").save(output_path, "PNG", quality=95)

            logger.info(f"封面图生成成功: {output_path}")
            return True, output_path, "封面图生成成功"

        except Exception as e:
            logger.error(f"封面图生成异常: {e}")
            return False, "", f"生成失败: {str(e)}"

    def _create_gradient(self, width: int, height: int, colors: list) -> Image.Image:
        """
        创建渐变背景

        Args:
            width: 图片宽度
            height: 图片高度
            colors: 渐变色 [(r1,g1,b1), (r2,g2,b2)]

        Returns:
            PIL Image对象
        """
        img = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(img)

        for y in range(height):
            ratio = y / height
            r = int(colors[0][0] + (colors[1][0] - colors[0][0]) * ratio)
            g = int(colors[0][1] + (colors[1][1] - colors[0][1]) * ratio)
            b = int(colors[0][2] + (colors[1][2] - colors[0][2]) * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        return img

    def _load_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        """
        加载字体

        Args:
            size: 字体大小
            bold: 是否粗体

        Returns:
            字体对象
        """
        try:
            if self._font_path:
                return ImageFont.truetype(self._font_path, size)
        except Exception:
            pass

        # 回退到默认字体
        return ImageFont.load_default()

    def _draw_wrapped_text(
        self, draw: ImageDraw.Draw, text: str, font,
        x: int, y: int, max_width: int, fill: tuple, line_spacing: int = 10
    ):
        """
        绘制自动换行的文字

        Args:
            draw: ImageDraw对象
            text: 文字内容
            font: 字体
            x: 起始X坐标
            y: 起始Y坐标
            max_width: 最大行宽
            fill: 文字颜色
            line_spacing: 行间距
        """
        lines = []
        current_line = ""

        for char in text:
            test_line = current_line + char
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_width = bbox[2] - bbox[0]

            if line_width > max_width:
                if current_line:
                    lines.append(current_line)
                current_line = char
            else:
                current_line = test_line

        if current_line:
            lines.append(current_line)

        current_y = y
        for line in lines:
            draw.text((x, current_y), line, fill=fill, font=font)
            bbox = draw.textbbox((0, 0), line, font=font)
            line_height = bbox[3] - bbox[1]
            current_y += line_height + line_spacing

    def _draw_tag(
        self, draw: ImageDraw.Draw, text: str, font,
        x: int, y: int, bg_color: tuple, text_color: tuple
    ) -> int:
        """
        绘制关键词标签（圆角矩形+文字）

        Args:
            draw: ImageDraw对象
            text: 标签文字
            font: 字体
            x: 起始X坐标
            y: 起始Y坐标
            bg_color: 背景颜色
            text_color: 文字颜色

        Returns:
            标签总宽度
        """
        # 计算文字尺寸
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # 标签尺寸（加内边距）
        padding_x = 20
        padding_y = 10
        tag_width = text_width + padding_x * 2
        tag_height = text_height + padding_y * 2

        # 绘制圆角矩形背景
        corner_radius = 15
        draw.rounded_rectangle(
            [(x, y), (x + tag_width, y + tag_height)],
            radius=corner_radius,
            fill=bg_color,
        )

        # 绘制文字
        text_x = x + padding_x
        text_y = y + padding_y
        draw.text((text_x, text_y), text, fill=text_color, font=font)

        return tag_width

    def _draw_corner_decorations(
        self, draw: ImageDraw.Draw, width: int, height: int, color: tuple
    ):
        """
        绘制四角装饰线条

        Args:
            draw: ImageDraw对象
            width: 图片宽度
            height: 图片高度
            color: 装饰线颜色
        """
        line_len = 40
        line_width = 2

        # 左上角
        draw.line([(40, 40), (40 + line_len, 40)], fill=color, width=line_width)
        draw.line([(40, 40), (40, 40 + line_len)], fill=color, width=line_width)

        # 右上角
        draw.line([(width - 40, 40), (width - 40 - line_len, 40)], fill=color, width=line_width)
        draw.line([(width - 40, 40), (width - 40, 40 + line_len)], fill=color, width=line_width)

        # 左下角
        draw.line([(40, height - 40), (40 + line_len, height - 40)], fill=color, width=line_width)
        draw.line([(40, height - 40), (40, height - 40 - line_len)], fill=color, width=line_width)

        # 右下角
        draw.line([(width - 40, height - 40), (width - 40 - line_len, height - 40)], fill=color, width=line_width)
        draw.line([(width - 40, height - 40), (width - 40, height - 40 - line_len)], fill=color, width=line_width)


# 创建全局服务实例
cover_generator_service = CoverGeneratorService()
