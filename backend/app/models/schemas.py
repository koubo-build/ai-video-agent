"""
Pydantic 数据模型定义
包含所有 API 的请求和响应模型
用于数据验证、序列化和文档生成
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ==================== 枚举类型定义 ====================

class Platform(str, Enum):
    """平台枚举"""
    douyin = "douyin"
    xiaohongshu = "xiaohongshu"
    bilibili = "bilibili"


class RewriteStyle(str, Enum):
    """文案改写风格枚举"""
    suspense = "suspense"      # 悬疑风
    knowledge = "knowledge"    # 知识科普风
    emotional = "emotional"    # 情感共鸣风


class ModelMode(str, Enum):
    """模型模式枚举：云端/本地"""
    cloud = "cloud"
    local = "local"


class VoiceEngine(str, Enum):
    """语音合成引擎枚举"""
    edge_tts = "edge-tts"
    elevenlabs = "elevenlabs"
    cosyvoice = "cosyvoice"


class VoiceCloneMode(str, Enum):
    """声音克隆模式枚举"""
    rvc = "rvc"
    elevenlabs = "elevenlabs"


class DigitalHumanEngine(str, Enum):
    """数字人引擎枚举"""
    wav2lip = "wav2lip"
    runway = "runway"
    hifly = "hifly"


class VideoStyle(str, Enum):
    """视频风格枚举"""
    tech = "tech"          # 科技风
    emotional = "emotional"  # 情感风
    suspense = "suspense"   # 悬疑风


class ModelStatusEnum(str, Enum):
    """模型运行状态枚举"""
    running = "running"
    stopped = "stopped"
    error = "error"


# ==================== 文案模块请求/响应模型 ====================

class ScriptExtractRequest(BaseModel):
    """文案提取请求"""
    url: str = Field(..., description="视频/笔记链接", examples=["https://www.douyin.com/video/xxx"])
    platform: Platform = Field(..., description="平台类型: douyin/xiaohongshu")


class ScriptExtractResponse(BaseModel):
    """文案提取响应"""
    success: bool = Field(..., description="是否成功")
    text: str = Field(default="", description="提取的文案内容")
    title: str = Field(default="", description="原始标题")
    author: str = Field(default="", description="作者")
    platform: str = Field(..., description="来源平台")
    message: str = Field(default="", description="附加信息")


class ScriptRewriteRequest(BaseModel):
    """文案改写请求"""
    text: str = Field(..., description="原始文案内容", min_length=10)
    style: RewriteStyle = Field(default=RewriteStyle.suspense, description="改写风格")
    model_mode: ModelMode = Field(default=ModelMode.cloud, description="模型模式: cloud/local")


class ScriptRewriteResponse(BaseModel):
    """文案改写响应"""
    success: bool = Field(..., description="是否成功")
    original_text: str = Field(..., description="原始文案")
    rewritten_text: str = Field(default="", description="改写后的文案")
    style: str = Field(..., description="改写风格")
    model_mode: str = Field(..., description="使用的模型模式")
    word_count: int = Field(default=0, description="改写后字数")
    message: str = Field(default="", description="附加信息")


class TitleGenerateRequest(BaseModel):
    """标题生成请求"""
    text: str = Field(..., description="文案内容", min_length=10)


class TitleGenerateResponse(BaseModel):
    """标题生成响应"""
    success: bool = Field(..., description="是否成功")
    title: str = Field(default="", description="生成的标题")
    keywords: List[str] = Field(default_factory=list, description="关键词列表")
    emotion_words: List[str] = Field(default_factory=list, description="情感词列表")
    hook: str = Field(default="", description="钩子句/开头引导语")
    message: str = Field(default="", description="附加信息")


# ==================== 声音模块请求/响应模型 ====================

class VoiceCloneResponse(BaseModel):
    """声音克隆响应"""
    success: bool = Field(..., description="是否成功")
    voice_id: str = Field(default="", description="克隆后的声音ID")
    voice_name: str = Field(default="", description="声音名称")
    mode: str = Field(..., description="克隆模式: rvc/elevenlabs")
    message: str = Field(default="", description="附加信息")


class VoiceSynthesizeRequest(BaseModel):
    """语音合成请求"""
    text: str = Field(..., description="要合成的文案内容", min_length=1)
    voice_id: str = Field(default="zh-CN-XiaoxiaoNeural", description="声音ID/名称")
    engine: VoiceEngine = Field(default=VoiceEngine.edge_tts, description="合成引擎")


class VoiceSynthesizeResponse(BaseModel):
    """语音合成响应"""
    success: bool = Field(..., description="是否成功")
    audio_path: str = Field(default="", description="生成的音频文件路径")
    duration: float = Field(default=0.0, description="音频时长（秒）")
    engine: str = Field(..., description="使用的合成引擎")
    message: str = Field(default="", description="附加信息")


class VoiceInfo(BaseModel):
    """声音信息模型"""
    voice_id: str = Field(..., description="声音ID")
    voice_name: str = Field(..., description="声音名称")
    mode: str = Field(..., description="克隆模式")
    created_at: Optional[datetime] = Field(default=None, description="创建时间")


class VoiceListResponse(BaseModel):
    """声音列表响应"""
    success: bool = Field(default=True, description="是否成功")
    voices: List[VoiceInfo] = Field(default_factory=list, description="声音列表")
    total: int = Field(default=0, description="声音总数")


# ==================== 数字人模块请求/响应模型 ====================

class DigitalHumanGenerateRequest(BaseModel):
    """数字人视频生成请求"""
    audio_path: str = Field(..., description="音频文件路径")
    face_image: str = Field(..., description="人脸图片路径")
    engine: DigitalHumanEngine = Field(default=DigitalHumanEngine.wav2lip, description="数字人引擎")


class DigitalHumanGenerateResponse(BaseModel):
    """数字人视频生成响应"""
    success: bool = Field(..., description="是否成功")
    task_id: str = Field(default="", description="异步任务ID，用于查询状态")
    message: str = Field(default="任务已提交，请通过task_id查询进度", description="附加信息")


class DigitalHumanStatusResponse(BaseModel):
    """数字人生成状态响应"""
    success: bool = Field(..., description="是否成功")
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending/processing/completed/failed")
    progress: int = Field(default=0, description="进度百分比 0-100")
    video_path: Optional[str] = Field(default=None, description="生成的视频路径（完成时返回）")
    message: str = Field(default="", description="附加信息")


# ==================== 视频混剪模块请求/响应模型 ====================

class VideoMixRequest(BaseModel):
    """视频混剪请求"""
    script: str = Field(..., description="文案内容，用于匹配背景素材")
    audio_path: str = Field(..., description="音频文件路径")
    face_video_path: str = Field(..., description="数字人视频文件路径")
    style: VideoStyle = Field(default=VideoStyle.tech, description="视频风格")


class VideoMixResponse(BaseModel):
    """视频混剪响应"""
    success: bool = Field(..., description="是否成功")
    output_path: str = Field(default="", description="输出视频路径")
    duration: float = Field(default=0.0, description="视频时长（秒）")
    message: str = Field(default="", description="附加信息")


class MusicListResponse(BaseModel):
    """背景音乐列表响应"""
    success: bool = Field(default=True, description="是否成功")
    music_list: List[dict] = Field(default_factory=list, description="音乐列表")
    category: str = Field(..., description="分类")


class MaterialSearchResponse(BaseModel):
    """素材搜索响应"""
    success: bool = Field(default=True, description="是否成功")
    materials: List[dict] = Field(default_factory=list, description="素材列表")
    total: int = Field(default=0, description="总数")
    keyword: str = Field(..., description="搜索关键词")


# ==================== 发布模块请求/响应模型 ====================

class CoverGenerateRequest(BaseModel):
    """封面图生成请求"""
    title: str = Field(..., description="视频标题")
    keywords: List[str] = Field(default_factory=list, description="关键词列表")
    style: VideoStyle = Field(default=VideoStyle.tech, description="封面风格")


class CoverGenerateResponse(BaseModel):
    """封面图生成响应"""
    success: bool = Field(..., description="是否成功")
    cover_path: str = Field(default="", description="封面图路径")
    message: str = Field(default="", description="附加信息")


class PublishRequest(BaseModel):
    """一键发布请求"""
    video_path: str = Field(..., description="视频文件路径")
    title: str = Field(..., description="视频标题")
    cover_path: str = Field(..., description="封面图路径")
    platforms: List[Platform] = Field(..., description="发布平台列表")


class PlatformPublishResult(BaseModel):
    """单个平台发布结果"""
    platform: str = Field(..., description="平台名称")
    success: bool = Field(..., description="是否成功")
    post_id: Optional[str] = Field(default=None, description="发布后的内容ID")
    message: str = Field(default="", description="附加信息")


class PublishResponse(BaseModel):
    """一键发布响应"""
    success: bool = Field(..., description="整体是否成功")
    results: List[PlatformPublishResult] = Field(default_factory=list, description="各平台发布结果")
    message: str = Field(default="", description="附加信息")


class AccountInfo(BaseModel):
    """平台账号信息"""
    platform: str = Field(..., description="平台名称")
    username: str = Field(default="", description="用户名")
    is_bound: bool = Field(default=False, description="是否已绑定")


class AccountListResponse(BaseModel):
    """已绑定账号列表响应"""
    success: bool = Field(default=True, description="是否成功")
    accounts: List[AccountInfo] = Field(default_factory=list, description="账号列表")


# ==================== 监控台请求/响应模型 ====================

class ModelStatus(BaseModel):
    """模型运行状态"""
    name: str = Field(..., description="模型名称")
    status: ModelStatusEnum = Field(default=ModelStatusEnum.stopped, description="运行状态")
    latency_ms: Optional[float] = Field(default=None, description="响应延迟（毫秒）")
    last_check: Optional[datetime] = Field(default=None, description="上次检查时间")
    error_message: Optional[str] = Field(default=None, description="错误信息")


class MonitorStatusResponse(BaseModel):
    """监控台状态响应"""
    success: bool = Field(default=True, description="是否成功")
    models: List[ModelStatus] = Field(default_factory=list, description="模型状态列表")


class RestartResponse(BaseModel):
    """重启模型响应"""
    success: bool = Field(..., description="是否成功")
    model_name: str = Field(..., description="模型名称")
    message: str = Field(default="", description="附加信息")


class LogEntry(BaseModel):
    """日志条目"""
    timestamp: datetime = Field(..., description="时间戳")
    level: str = Field(..., description="日志级别")
    message: str = Field(..., description="日志内容")


class LogListResponse(BaseModel):
    """日志列表响应"""
    success: bool = Field(default=True, description="是否成功")
    logs: List[LogEntry] = Field(default_factory=list, description="日志列表")
    total: int = Field(default=0, description="日志总数")


# ==================== 通用响应模型 ====================

class ErrorResponse(BaseModel):
    """通用错误响应"""
    success: bool = Field(default=False, description="是否成功")
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(default=None, description="详细错误信息")
