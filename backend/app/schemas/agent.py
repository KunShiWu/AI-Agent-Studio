
from typing import Any, Literal

from pydantic import BaseModel, Field, ConfigDict
from app.schemas.skill import (
    SkillSelection,
    LoadedSkill,
)

class AgentConfig(BaseModel):
    """智能体配置。"""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(
        default="AI学习助手",
        min_length=1,
        max_length=50,
        description="智能体名称",
    )

    role: str = Field(
        default="人工智能学习助手",
        min_length=1,
        max_length=200,
        description="智能体角色设定",
    )

    system_prompt: str = Field(
        default="",
        max_length=6000,
        description="学生自定义提示词",
    )

    tool_names: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="智能体选择的MCP工具",
    )
    skills: list[SkillSelection] = Field(
    default_factory=list,
    max_length=8,
    description="智能体装配的技能配置",
    )

class AgentRunRequest(BaseModel):
    """智能体运行请求。"""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    config: AgentConfig

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="用户发送的消息",
    )


class ToolCallRecord(BaseModel):
    """单次工具调用记录。"""

    call_id: str

    name: str

    arguments: dict[str, Any]

    result: str | None = None

    status: Literal[
        "success",
        "error",
        "not_executed",
    ] = "not_executed"
class AgentPreviewResponse(BaseModel):
    agent_name: str
    prompt_preview: str
    enabled_tools: list[str]
    loaded_skills: list[LoadedSkill]

class AgentRunResponse(BaseModel):
    """智能体运行响应。"""

    agent_name: str

    model: str

    answer: str

    enabled_tools: list[str]

    tool_calls: list[ToolCallRecord]

    loaded_skills: list[LoadedSkill] = Field(
        default_factory=list,
    )