"""
数字人模块API路由
提供数字人视频生成和状态查询两个接口
"""

from fastapi import APIRouter, HTTPException, status

from app.models.schemas import (
    DigitalHumanGenerateRequest,
    DigitalHumanGenerateResponse,
    DigitalHumanStatusResponse,
    ErrorResponse,
)
from app.services.digital_human import digital_human_service

router = APIRouter(prefix="/api/digital-human", tags=["数字人模块"])


@router.post(
    "/generate",
    response_model=DigitalHumanGenerateResponse,
    summary="生成数字人视频",
    description="根据音频和人脸图片生成数字人说话视频，支持Wav2Lip/Runway/飞影",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def generate_digital_human(request: DigitalHumanGenerateRequest):
    """
    生成数字人视频接口

    - **audio_path**: 音频文件路径
    - **face_image**: 人脸图片路径
    - **engine**: 数字人引擎 (wav2lip/runway/hifly)
    """
    try:
        success, task_id, message = await digital_human_service.generate(
            audio_path=request.audio_path,
            face_image=request.face_image,
            engine=request.engine.value,
        )

        if success:
            return DigitalHumanGenerateResponse(
                success=True,
                task_id=task_id,
                message=message,
            )
        else:
            return DigitalHumanGenerateResponse(
                success=False,
                task_id=task_id,
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"数字人视频生成失败: {str(e)}",
        )


@router.get(
    "/status/{task_id}",
    response_model=DigitalHumanStatusResponse,
    summary="查询生成状态",
    description="根据任务ID查询数字人视频的生成状态和进度",
    responses={404: {"model": ErrorResponse}},
)
async def get_digital_human_status(task_id: str):
    """
    查询数字人生成状态接口

    - **task_id**: 任务ID
    """
    try:
        task_status = digital_human_service.get_task_status(task_id)

        if not task_status:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"任务不存在: {task_id}",
            )

        return DigitalHumanStatusResponse(
            success=True,
            task_id=task_status.get("task_id", task_id),
            status=task_status.get("status", "unknown"),
            progress=task_status.get("progress", 0),
            video_path=task_status.get("video_path"),
            message=task_status.get("message", ""),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询状态失败: {str(e)}",
        )
