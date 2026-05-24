"""
发布模块API路由
提供封面图生成、一键发布、已绑定账号三个接口
"""

from fastapi import APIRouter, HTTPException, status

from app.models.schemas import (
    CoverGenerateRequest,
    CoverGenerateResponse,
    PublishRequest,
    PublishResponse,
    PlatformPublishResult,
    AccountListResponse,
    AccountInfo,
    ErrorResponse,
)
from app.services.cover_generator import cover_generator_service
from app.services.publisher import publisher_service

router = APIRouter(prefix="/api/publish", tags=["发布模块"])


@router.post(
    "/generate-cover",
    response_model=CoverGenerateResponse,
    summary="生成封面图",
    description="根据标题和关键词生成风格化的视频封面图",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def generate_cover(request: CoverGenerateRequest):
    """
    封面图生成接口

    - **title**: 视频标题
    - **keywords**: 关键词列表
    - **style**: 封面风格 (tech/emotional/suspense)
    """
    try:
        success, cover_path, message = cover_generator_service.generate_cover(
            title=request.title,
            keywords=request.keywords,
            style=request.style.value,
        )

        if success:
            return CoverGenerateResponse(
                success=True,
                cover_path=cover_path,
                message=message,
            )
        else:
            return CoverGenerateResponse(
                success=False,
                cover_path="",
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"封面图生成失败: {str(e)}",
        )


@router.post(
    "/publish",
    response_model=PublishResponse,
    summary="一键发布",
    description="将视频一键发布到多个平台（抖音/小红书/B站）",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def publish_video(request: PublishRequest):
    """
    一键发布接口

    - **video_path**: 视频文件路径
    - **title**: 视频标题
    - **cover_path**: 封面图路径
    - **platforms**: 发布平台列表
    """
    try:
        # 验证视频文件存在
        import os
        if not os.path.exists(request.video_path):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"视频文件不存在: {request.video_path}",
            )

        # 验证至少选择一个平台
        if not request.platforms:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请至少选择一个发布平台",
            )

        # 调用多平台发布服务
        platform_strs = [p.value for p in request.platforms]
        results = await publisher_service.publish_multi_platform(
            video_path=request.video_path,
            title=request.title,
            cover_path=request.cover_path,
            platforms=platform_strs,
        )

        # 转换结果格式
        platform_results = [
            PlatformPublishResult(
                platform=r["platform"],
                success=r["success"],
                post_id=r.get("post_id"),
                message=r["message"],
            )
            for r in results
        ]

        # 判断整体是否成功（至少一个平台成功即可）
        overall_success = any(r.success for r in platform_results)

        return PublishResponse(
            success=overall_success,
            results=platform_results,
            message="发布完成" if overall_success else "所有平台发布失败",
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"发布失败: {str(e)}",
        )


@router.get(
    "/accounts",
    response_model=AccountListResponse,
    summary="获取已绑定账号",
    description="获取各平台已绑定的账号信息",
)
async def get_accounts():
    """获取已绑定的平台账号列表"""
    try:
        accounts_data = publisher_service.get_bound_accounts()

        account_list = [
            AccountInfo(
                platform=a["platform"],
                username=a.get("username", ""),
                is_bound=a.get("is_bound", False),
            )
            for a in accounts_data
        ]

        return AccountListResponse(
            success=True,
            accounts=account_list,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取账号信息失败: {str(e)}",
        )
