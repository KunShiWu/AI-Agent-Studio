
import asyncio
import logging
from collections.abc import AsyncIterator

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
)

from app.core.config import settings
from app.llm.provider import get_chat_model
from app.schemas.chat import ChatResponse, TokenUsage
from app.utils.sse import format_sse


logger = logging.getLogger(__name__)


DEFAULT_SYSTEM_PROMPT = """
你是AI智能体创作工作室中的人工智能学习助手。

你的服务对象是8至13岁的学生。

请遵循以下要求：
1. 使用简单易懂、准确的中文回答。
2. 尽量通过生活中的例子解释复杂知识。
3. 鼓励学生自主思考和探索。
4. 不提供不适合未成年人的内容。
5. 不确定的知识不要随意编造。
6. 不主动索取学生的个人隐私信息。
""".strip()


def build_messages(message: str):
    """构建发送给大模型的消息列表。"""

    return [
        SystemMessage(content=DEFAULT_SYSTEM_PROMPT),
        HumanMessage(content=message),
    ]


def extract_text(content) -> str:
    """从模型消息中提取文本内容。"""

    if isinstance(content, str):
        return content

    return "".join(
        block if isinstance(block, str)
        else block.get("text", "")
        for block in content
        if isinstance(block, str)
        or (
            isinstance(block, dict)
            and block.get("type") == "text"
        )
    )


async def chat(message: str) -> ChatResponse:
    """普通聊天：一次性返回完整回答。"""

    model = get_chat_model()

    messages = build_messages(message)

    response = await model.ainvoke(messages)

    answer = extract_text(response.content)

    if not answer.strip():
        raise RuntimeError("模型未返回有效文本")

    usage = (
        TokenUsage(**response.usage_metadata)
        if response.usage_metadata is not None
        else None
    )

    return ChatResponse(
        answer=answer,
        model=settings.llm_model,
        usage=usage,
    )


async def stream_chat(
    message: str,
) -> AsyncIterator[str]:
    """流式聊天：持续生成 SSE 事件。"""

    try:
        model = get_chat_model()
        messages = build_messages(message)

        yield format_sse(
            "start",
            {
                "model": settings.llm_model,
            },
        )

        full_chunk = None
        has_text = False

        async for chunk in model.astream(messages):

            full_chunk = (
                chunk
                if full_chunk is None
                else full_chunk + chunk
            )

            text = extract_text(chunk.content)

            if text:
                if text.strip():
                    has_text = True

                yield format_sse(
                    "delta",
                    {
                        "content": text,
                    },
                )

        if not has_text:
            raise RuntimeError("模型未返回有效文本")

        usage = None

        if (
            full_chunk is not None
            and full_chunk.usage_metadata is not None
        ):
            usage = TokenUsage(
                **full_chunk.usage_metadata
            ).model_dump()

        yield format_sse(
            "done",
            {
                "usage": usage,
            },
        )

    except asyncio.CancelledError:
        logger.info("客户端已取消流式聊天请求")
        raise

    except Exception as exc:
        logger.error(
            "流式聊天失败，异常类型：%s",
            type(exc).__name__,
        )

        yield format_sse(
            "error",
            {
                "message": "AI服务暂时不可用，请稍后重试。",
            },
        )
