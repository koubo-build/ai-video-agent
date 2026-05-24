"""
声音模块API路由
提供声音克隆、语音合成、声音列表三个接口
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status

from app.models.schemas import (
    VoiceCloneResponse,
    VoiceSynthesizeRequest,
    VoiceSynthesizeResponse,
    VoiceListResponse,
    VoiceInfo,
    ErrorResponse,
)
from app.services.voice_clone import voice_clone_service
from app.services.tts import tts_service

router = APIRouter(prefix="/api/voice", tags=["声音模块"])


@router.post(
    "/clone",
    response_model=VoiceCloneResponse,
    summary="克隆声音",
    description="上传音频文件克隆声音，支持RVC本地克隆和ElevenLabs云端克隆",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def clone_voice(
    audio_file: UploadFile = File(..., description="音频文件（mp3/wav/m4a/ogg）"),
    voice_name: str = Form(..., description="声音名称"),
    mode: str = Form(default="rvc", description="克隆模式: rvc/elevenlabs"),
):
    """
    声音克隆接口

    - **audio_file**: 音频文件（multipart上传）
    - **voice_name**: 声音名称
    - **mode**: 克隆模式 (rvc/elevenlabs)
    """
    try:
        # 验证文件格式
        if not audio_file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="文件名不能为空",
            )

        allowed_extensions = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
        file_ext = audio_file.filename[audio_file.filename.rfind("."):].lower()
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的音频格式: {file_ext}",
            )

        # 验证克隆模式
        if mode not in ("rvc", "elevenlabs"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的克隆模式: {mode}，仅支持 rvc/elevenlabs",
            )

        # 读取文件内容
        audio_content = await audio_file.read()

        # 调用克隆服务
        success, voice_id, returned_name, message = await voice_clone_service.clone_voice(
            audio_file_content=audio_content,
            filename=audio_file.filename,
            voice_name=voice_name,
            mode=mode,
        )

        if success:
            return VoiceCloneResponse(
                success=True,
                voice_id=voice_id,
                voice_name=returned_name,
                mode=mode,
                message=message,
            )
        else:
            return VoiceCloneResponse(
                success=False,
                voice_id="",
                voice_name=voice_name,
                mode=mode,
                message=message,
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"声音克隆失败: {str(e)}",
        )


@router.post(
    "/synthesize",
    response_model=VoiceSynthesizeResponse,
    summary="语音合成",
    description="将文案转换为语音，支持Edge-TTS（免费）、ElevenLabs、CosyVoice",
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def synthesize_voice(request: VoiceSynthesizeRequest):
    """
    语音合成接口

    - **text**: 要合成的文案内容
    - **voice_id**: 声音ID/名称
    - **engine**: 合成引擎 (edge-tts/elevenlabs/cosyvoice)
    """
    try:
        success, audio_path, duration, message = await tts_service.synthesize(
            text=request.text,
            voice_id=request.voice_id,
            engine=request.engine.value,
        )

        if success:
            return VoiceSynthesizeResponse(
                success=True,
                audio_path=audio_path,
                duration=duration,
                engine=request.engine.value,
                message=message,
            )
        else:
            return VoiceSynthesizeResponse(
                success=False,
                audio_path="",
                duration=0.0,
                engine=request.engine.value,
                message=message,
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"语音合成失败: {str(e)}",
        )


@router.get(
    "/voices",
    response_model=VoiceListResponse,
    summary="获取声音列表",
    description="获取已克隆的声音列表",
)
async def get_voices():
    """获取已克隆的声音列表"""
    try:
        voices_data = voice_clone_service.get_voices_list()

        voice_list = [
            VoiceInfo(
                voice_id=v.get("voice_id", ""),
                voice_name=v.get("voice_name", ""),
                mode=v.get("mode", ""),
                created_at=v.get("created_at"),
            )
            for v in voices_data
        ]

        return VoiceListResponse(
            success=True,
            voices=voice_list,
            total=len(voice_list),
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取声音列表失败: {str(e)}",
        )
