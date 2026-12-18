from collections.abc import Sequence

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
)

from app.schemas.agent import (
    AgentHistoryTurn,
    MAX_MEMORY_TURNS,
    MAX_MEMORY_CHARS,
)


def select_memory_history(
    history: Sequence[AgentHistoryTurn] | None = None,
) -> list[AgentHistoryTurn]:
    """筛选符合轮数和字符限制的历史问答。"""

    selected: list[AgentHistoryTurn] = []
    total_chars = 0

    for turn in reversed((history or [])[-MAX_MEMORY_TURNS:]):

        turn_chars = len(turn.question) + len(turn.answer)

        if total_chars + turn_chars > MAX_MEMORY_CHARS:
            break

        selected.append(turn)
        total_chars += turn_chars

    return list(reversed(selected))


def build_agent_messages(
    message: str,
    history: Sequence[AgentHistoryTurn] | None = None,
) -> list[BaseMessage]:
    """将历史问答和当前消息转换为模型消息。"""

    message = message.strip()

    if not message:
        raise ValueError("用户消息不能为空")

    messages: list[BaseMessage] = []

    for turn in select_memory_history(history):

        messages.append(
            HumanMessage(content=turn.question)
        )

        messages.append(
            AIMessage(content=turn.answer)
        )

    messages.append(
        HumanMessage(content=message)
    )

    return messages