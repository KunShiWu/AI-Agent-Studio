
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.config import settings
from app.llm.provider import get_chat_model
from app.schemas.chat import ChatResponse, TokenUsage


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


async def chat(message: str) -> ChatResponse:
    """调用大模型并返回完整回答。"""

    model = get_chat_model()

    messages = build_messages(message)

    response = await model.ainvoke(messages)

    content = response.content

    if isinstance(content, str):
        answer = content
    else:
        answer = "".join(
            block if isinstance(block, str)
            else block.get("text", "")
            for block in content
            if isinstance(block, str)
            or (
                isinstance(block, dict)
                and block.get("type") == "text"
            )
        )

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
