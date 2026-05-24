"""
监控台API路由
提供模型状态查询、模型重启、日志查看三个接口
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.models.schemas import (
    MonitorStatusResponse,
    RestartResponse,
    LogListResponse,
    LogEntry,
    ErrorResponse,
)
from app.services.model_manager import model_manager_service

router = APIRouter(prefix="/api/monitor", tags=["监控台"])


@router.get(
    "/status",
    response_model=MonitorStatusResponse,
    summary="获取模型运行状态",
    description="获取所有模型服务的运行状态、响应延迟等信息",
)
async def get_model_status():
    """获取所有模型运行状态"""
    try:
        models = await model_manager_service.check_all_models()

        return MonitorStatusResponse(
            success=True,
            models=models,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取模型状态失败: {str(e)}",
        )


@router.post(
    "/restart/{model_name}",
    response_model=RestartResponse,
    summary="重启指定模型",
    description="重启指定的模型服务（仅支持本地模型）",
    responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def restart_model(model_name: str):
    """
    重启指定模型

    - **model_name**: 模型名称（如 ollama/rvc/wav2lip）
    """
    try:
        success, message = await model_manager_service.restart_model(model_name)

        if success:
            return RestartResponse(
                success=True,
                model_name=model_name,
                message=message,
            )
        else:
            return RestartResponse(
                success=False,
                model_name=model_name,
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"重启模型失败: {str(e)}",
        )


@router.get(
    "/logs",
    response_model=LogListResponse,
    summary="获取最近日志",
    description="获取最近的应用运行日志",
)
async def get_logs(
    limit: int = Query(default=50, description="最大返回条数", ge=1, le=200),
):
    """
    获取最近日志

    - **limit**: 最大返回条数（1-200）
    """
    try:
        log_data = model_manager_service.get_recent_logs(limit=limit)

        log_entries = [
            LogEntry(
                timestamp=log.get("timestamp", ""),
                level=log.get("level", "INFO"),
                message=log.get("message", ""),
            )
            for log in log_data
        ]

        return LogListResponse(
            success=True,
            logs=log_entries,
            total=len(log_entries),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取日志失败: {str(e)}",
        )
