
from pydantic import BaseModel, Field, ConfigDict


class AgentConfig(BaseModel):
    """智能体基础配置。"""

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

    tool_names: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="智能体选择的MCP工具名称列表",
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
