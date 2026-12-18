
from collections.abc import Sequence
from typing import Any

from langchain.agents import create_agent
from langchain_core.tools import BaseTool
from app.agent.memory import build_agent_messages
from app.schemas.agent import AgentHistoryTurn
from app.llm.provider import get_chat_model
from app.services.chat_service import DEFAULT_SYSTEM_PROMPT


def create_studio_agent(
    tools: Sequence[BaseTool] | None = None,
    system_prompt: str | None = None,
):
    """创建智能体创作工作室的基础Agent。"""

    model = get_chat_model()

    agent = create_agent(
        model=model,
        tools=list(tools or []),
        system_prompt=(
            system_prompt
            if system_prompt is not None
            else DEFAULT_SYSTEM_PROMPT
        ),
    )

    return agent


async def run_agent(
    agent,
    message: str,
    history: Sequence[AgentHistoryTurn] | None = None,
) -> dict[str, Any]:

    """运行包含短期记忆的Agent。"""

    result = await agent.ainvoke(
        {
            "messages": build_agent_messages(
                message,
                history,
            )
        },
        config={
            "recursion_limit": 20,
        },
    )

    return result