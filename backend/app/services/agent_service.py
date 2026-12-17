
from typing import Any

from app.agent.runtime import (
    create_studio_agent,
    run_agent,
)

from app.mcp_client.manager import get_selected_tools

from app.schemas.agent import AgentRunRequest

from app.services.chat_service import DEFAULT_SYSTEM_PROMPT


AGENT_TOOL_RULES = """

工具使用要求：

1. 根据用户任务选择当前已装配的工具。
2. 需要精确数学计算且已装配计算器时，应使用计算器。
3. 查询工作室知识库时，应使用对应的知识查询工具。
4. 需要随机素材时，应使用对应的随机工具。
5. 不得编造工具执行结果。
6. 如果没有装配完成任务所需的工具，应如实说明。
7. 不得声称已经执行实际未调用的工具。
8. 工具执行失败时，应如实说明失败情况。
""".strip()


async def run_configured_agent(
    request: AgentRunRequest,
) -> dict[str, Any]:
    """根据智能体配置构建并运行Agent。"""

    config = request.config

    # 1. 根据配置加载允许使用的工具
    tools = await get_selected_tools(
        config.tool_names
    )

    # 2. 获取实际加载的工具名称
    enabled_tool_names = [
        tool.name
        for tool in tools
    ]

    # 3. 构建基础系统提示词
    system_prompt = (
        DEFAULT_SYSTEM_PROMPT
        + f"\n\n当前智能体名称：{config.name}"
        + "\n\n当前已装配工具："
        + (
            "、".join(enabled_tool_names)
            if enabled_tool_names
            else "无"
        )
        + "\n\n"
        + AGENT_TOOL_RULES
    )

    # 4. 根据当前配置创建独立Agent
    agent = create_studio_agent(
        tools=tools,
        system_prompt=system_prompt,
    )

    # 5. 执行Agent
    result = await run_agent(
        agent,
        request.message,
    )

    # 6. 返回执行结果
    return {
        "agent_name": config.name,
        "enabled_tools": enabled_tool_names,
        "messages": result["messages"],
    }
