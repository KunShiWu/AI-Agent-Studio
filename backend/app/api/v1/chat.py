
import logging
from fastapi import Depends

from app.dependencies.auth import (
    require_authenticated_request,
)
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat, stream_chat


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["聊天"],
    dependencies=[
    Depends(require_authenticated_request)
],
)


@router.post("/chat", response_model=ChatResponse)
async def create_chat(request: ChatRequest):
    """接收用户消息并返回完整AI回答。"""

    try:
        return await chat(request.message)

    except Exception as exc:
        logger.error(
            "大模型调用失败，异常类型：%s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=502,
            detail="AI服务暂时不可用，请稍后重试。",
        ) from exc


@router.post(
    "/chat/stream",
    response_class=StreamingResponse,
)
async def create_stream_chat(request: ChatRequest):
    """接收用户消息并流式返回AI回答。"""

    return StreamingResponse(
        stream_chat(request.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )
