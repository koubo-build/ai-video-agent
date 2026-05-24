"""
文案模块API路由
提供文案提取、改写、标题生成三个接口
"""

from fastapi import APIRouter, HTTPException, status

from app.models.schemas import (
    ScriptExtractRequest,
    ScriptExtractResponse,
    ScriptRewriteRequest,
    ScriptRewriteResponse,
    TitleGenerateRequest,
    TitleGenerateResponse,
    ErrorResponse,
)
from app.services.extractor import extractor_service
from app.services.rewriter import rewriter_service

router = APIRouter(prefix="/api/script", tags=["文案模块"])


@router.post(
    "/extract",
    response_model=ScriptExtractResponse,
    summary="提取文案",
    description="从抖音/小红书平台提取视频或笔记的文案内容",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def extract_script(request: ScriptExtractRequest):
    """
    提取文案接口

    - **url**: 视频/笔记链接
    - **platform**: 平台类型 (douyin/xiaohongshu)
    """
    try:
        if request.platform == "douyin":
            success, text, title, author = await extractor_service.extract_douyin(request.url)
        elif request.platform == "xiaohongshu":
            success, text, title, author = await extractor_service.extract_xiaohongshu(request.url)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的平台: {request.platform}",
            )

        if success:
            return ScriptExtractResponse(
                success=True,
                text=text,
                title=title,
                author=author,
                platform=request.platform.value,
                message="提取成功",
            )
        else:
            return ScriptExtractResponse(
                success=False,
                text="",
                title="",
                author="",
                platform=request.platform.value,
                message=text or "提取失败",
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文案提取失败: {str(e)}",
        )


@router.post(
    "/rewrite",
    response_model=ScriptRewriteResponse,
    summary="改写文案",
    description="将文案改写为指定风格（悬疑风/知识科普风/情感共鸣风），支持云端和本地模型",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def rewrite_script(request: ScriptRewriteRequest):
    """
    改写文案接口

    - **text**: 原始文案内容
    - **style**: 改写风格 (suspense/knowledge/emotional)
    - **model_mode**: 模型模式 (cloud/local)
    """
    try:
        success, rewritten_text, message = await rewriter_service.rewrite(
            text=request.text,
            style=request.style.value,
            model_mode=request.model_mode.value,
        )

        if success:
            return ScriptRewriteResponse(
                success=True,
                original_text=request.text,
                rewritten_text=rewritten_text,
                style=request.style.value,
                model_mode=request.model_mode.value,
                word_count=len(rewritten_text),
                message=message,
            )
        else:
            return ScriptRewriteResponse(
                success=False,
                original_text=request.text,
                rewritten_text="",
                style=request.style.value,
                model_mode=request.model_mode.value,
                word_count=0,
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文案改写失败: {str(e)}",
        )


@router.post(
    "/title",
    response_model=TitleGenerateResponse,
    summary="生成标题",
    description="根据文案内容自动生成吸引人的标题、关键词、情感词和钩子句",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def generate_title(request: TitleGenerateRequest):
    """
    标题生成接口

    - **text**: 文案内容
    """
    try:
        success, title, keywords, emotion_words, hook = await rewriter_service.generate_title(
            text=request.text,
        )

        if success:
            return TitleGenerateResponse(
                success=True,
                title=title,
                keywords=keywords,
                emotion_words=emotion_words,
                hook=hook,
                message="标题生成成功",
            )
        else:
            return TitleGenerateResponse(
                success=False,
                title="",
                keywords=[],
                emotion_words=[],
                hook="",
                message="标题生成失败",
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"标题生成失败: {str(e)}",
        )
