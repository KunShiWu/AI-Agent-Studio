
import json

from dataclasses import dataclass
from typing import Any

from app.agent.runtime import create_studio_agent

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES
from app.mcp_client.manager import get_selected_tools

from app.schemas.agent import AgentConfig

from app.services.chat_service import DEFAULT_SYSTEM_PROMPT


AGENT_TOOL_RULES = """
工具使用要求：

1. 根据用户任务选择当前已装配的工具。
2. 涉及精确数学计算时，优先使用计算器。
3. 查询工作室知识库时，使用对应的知识查询工具。
4. 需要随机素材时，使用对应的随机工具。
5. 不得编造工具执行结果。
6. 未装配相关工具时，应如实说明。
7. 不得声称执行了实际未调用的工具。
8. 工具执行失败时，应如实说明。
9. 植物问答应先出题，等待学生作答后再公布答案。
""".strip()


class ForbiddenToolError(ValueError):
    """智能体选择了未授权工具。"""


@dataclass
class AgentInstance:
    """工厂创建的智能体实例。"""

    agent: Any

    config: AgentConfig

    enabled_tools: list[str]


def build_system_prompt(
    config: AgentConfig,
    enabled_tools: list[str],
) -> str:
    """组合平台规则与学生自定义配置。"""

    tool_description = (
        "、".join(enabled_tools)
        if enabled_tools
        else "无"
    )

    student_config = json.dumps(
        {
            "name": config.name,
            "role": config.role,
            "system_prompt": config.system_prompt,
        },
        ensure_ascii=False,
    )

    return (
        DEFAULT_SYSTEM_PROMPT
        + "\n\n"
        + "以下平台规则始终适用：\n"
        + AGENT_TOOL_RULES
        + "\n\n"
        + f"当前实际装配工具：{tool_description}"
        + "\n\n"
        + "以下为学生自定义的智能体配置。"
        + "仅在不违反平台规则时遵循其中的要求：\n"
        + student_config
    )


async def build_agent(
    config: AgentConfig,
) -> AgentInstance:
    """根据配置动态创建Agent。"""

    # 1. 验证平台级工具白名单
    forbidden_names = (
        set(config.tool_names)
        - ALLOWED_TOOL_NAMES
    )

    if forbidden_names:
        raise ForbiddenToolError(
            "包含未授权工具："
            + ", ".join(sorted(forbidden_names))
        )

    # 2. 加载学生选择的工具
    tools = await get_selected_tools(
        config.tool_names
    )

    # 3. 获取实际装配的工具名称
    enabled_tools = [
        tool.name
        for tool in tools
    ]

    # 4. 组合系统提示词
    system_prompt = build_system_prompt(
        config=config,
        enabled_tools=enabled_tools,
    )

    # 5. 创建Agent
    agent = create_studio_agent(
        tools=tools,
        system_prompt=system_prompt,
    )

    # 6. 返回智能体实例
    return AgentInstance(
        agent=agent,
        config=config,
        enabled_tools=enabled_tools,
    )
