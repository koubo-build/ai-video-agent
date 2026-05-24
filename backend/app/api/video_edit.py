"""
视频混剪模块API路由
提供视频混剪、背景音乐列表、素材搜索三个接口
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.models.schemas import (
    VideoMixRequest,
    VideoMixResponse,
    MusicListResponse,
    MaterialSearchResponse,
    ErrorResponse,
)
from app.services.video_editor import video_editor_service
from app.services.pexels import pexels_service

router = APIRouter(prefix="/api/video-edit", tags=["视频混剪模块"])


@router.post(
    "/mix",
    response_model=VideoMixResponse,
    summary="混剪视频",
    description="将数字人视频、背景视频、字幕、背景音乐合成为完整短视频",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def mix_video(request: VideoMixRequest):
    """
    视频混剪接口

    - **script**: 文案内容，用于匹配背景素材关键词
    - **audio_path**: 音频文件路径
    - **face_video_path**: 数字人视频文件路径
    - **style**: 视频风格 (tech/emotional/suspense)
    """
    try:
        success, output_path, duration, message = await video_editor_service.mix_video(
            script=request.script,
            audio_path=request.audio_path,
            face_video_path=request.face_video_path,
            style=request.style.value,
        )

        if success:
            return VideoMixResponse(
                success=True,
                output_path=output_path,
                duration=duration,
                message=message,
            )
        else:
            return VideoMixResponse(
                success=False,
                output_path="",
                duration=0.0,
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"视频混剪失败: {str(e)}",
        )


@router.get(
    "/music",
    response_model=MusicListResponse,
    summary="获取背景音乐列表",
    description="按分类获取可用的背景音乐列表",
)
async def get_music_list(
    category: str = Query(
        default="",
        description="音乐分类: tech/emotional/suspense，为空则返回全部",
    )
):
    """
    获取背景音乐列表接口

    - **category**: 音乐分类 (tech/emotional/suspense)
    """
    try:
        success, music_list, returned_category = video_editor_service.get_music_list(category)

        return MusicListResponse(
            success=success,
            music_list=music_list,
            category=returned_category,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取音乐列表失败: {str(e)}",
        )


@router.get(
    "/materials",
    response_model=MaterialSearchResponse,
    summary="搜索素材",
    description="从Pexels搜索视频/图片素材",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def search_materials(
    keyword: str = Query(..., description="搜索关键词", min_length=1),
):
    """
    搜索素材接口

    - **keyword**: 搜索关键词
    """
    try:
        # 同时搜索视频和图片素材
        video_success, videos, video_msg = await pexels_service.search_videos(keyword, per_page=5)
        photo_success, photos, photo_msg = await pexels_service.search_photos(keyword, per_page=5)

        materials = []

        if video_success:
            for v in videos:
                materials.append({
                    "type": "video",
                    **v,
                })

        if photo_success:
            for p in photos:
                materials.append({
                    "type": "photo",
                    **p,
                })

        total = len(materials)
        message = f"视频: {video_msg}, 图片: {photo_msg}"

        return MaterialSearchResponse(
            success=bool(materials),
            materials=materials,
            total=total,
            keyword=keyword,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"素材搜索失败: {str(e)}",
        )
