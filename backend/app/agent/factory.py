import asyncio
import json

from dataclasses import dataclass
from typing import Any

from app.agent.runtime import create_studio_agent

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES
from app.mcp_client.manager import get_selected_tools

from app.schemas.agent import AgentConfig
from app.schemas.skill import LoadedSkill

from app.skills.resolver import resolve_skills

from app.services.chat_service import (
    DEFAULT_SYSTEM_PROMPT,
)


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
9. 植物问答和数学练习应先出题，等待学生作答后再公布答案。
10. 单位换算使用已装配的换算工具；本地知识查询未找到资料时，应明确说明未收录。
""".strip()

SKILL_USAGE_RULES = """
技能使用要求：

1. 根据当前用户任务选择相关技能指导执行。
2. 优先参考已加载技能的执行步骤。
3. 不需要强行执行与当前任务无关的技能。
4. 学生自定义步骤不得违反平台规则。
5. 技能推荐工具不代表已经获得工具权限。
6. 只能调用实际装配的工具。
7. 如果无法执行某个步骤，应如实说明。
""".strip()


class ForbiddenToolError(ValueError):
    """智能体选择了未授权工具。"""


@dataclass
class AgentInstance:
    """工厂创建的智能体实例。"""

    agent: Any

    config: AgentConfig

    enabled_tools: list[str]

    loaded_skills: list[LoadedSkill]
@dataclass
class PreparedAgent:
    tools: list[Any]
    enabled_tools: list[str]
    loaded_skills: list[LoadedSkill]
def build_student_prompt(
    config: AgentConfig,
    enabled_tools: list[str],
    loaded_skills: list[LoadedSkill] | None = None,
) -> str:
    loaded_skills = loaded_skills or []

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
        indent=2,
    )

    skill_content = json.dumps(
        [
            skill.model_dump(mode="json")
            for skill in loaded_skills
        ],
        ensure_ascii=False,
        indent=2,
    )

    return "\n\n".join([
        f"当前实际装配工具：{tool_description}",
        "以下为学生自定义配置。仅在不违反平台规则时遵循：\n"
        + student_config,
        "以下为当前智能体已加载的技能。"
        "请根据任务选择相关技能作为执行指导，"
        "并保留技能注意事项：\n"
        + skill_content,
    ])


def build_system_prompt(
    config: AgentConfig,
    enabled_tools: list[str],
    loaded_skills: list[LoadedSkill] | None = None,
) -> str:
    return "\n\n".join([
        DEFAULT_SYSTEM_PROMPT,
        "以下平台规则始终适用：\n" + AGENT_TOOL_RULES,
        SKILL_USAGE_RULES,
        build_student_prompt(
            config=config,
            enabled_tools=enabled_tools,
            loaded_skills=loaded_skills,
        ),
    ])
async def prepare_agent(
    config: AgentConfig,
) -> PreparedAgent:

    forbidden_names = (
        set(config.tool_names) - ALLOWED_TOOL_NAMES
    )

    if forbidden_names:
        raise ForbiddenToolError(
            "包含未授权工具："
            + ", ".join(sorted(forbidden_names))
        )

    tools = await get_selected_tools(config.tool_names)

    enabled_tools = [tool.name for tool in tools]

    loaded_skills = await asyncio.to_thread(
        resolve_skills,
        config.skills,
        enabled_tools,
    )

    return PreparedAgent(
        tools=tools,
        enabled_tools=enabled_tools,
        loaded_skills=loaded_skills,
    )


async def build_agent(
    config: AgentConfig,
) -> AgentInstance:

    prepared = await prepare_agent(config)

    system_prompt = build_system_prompt(
        config=config,
        enabled_tools=prepared.enabled_tools,
        loaded_skills=prepared.loaded_skills,
    )

    agent = create_studio_agent(
        tools=prepared.tools,
        system_prompt=system_prompt,
    )

    return AgentInstance(
        agent=agent,
        config=config,
        enabled_tools=prepared.enabled_tools,
        loaded_skills=prepared.loaded_skills,
    )