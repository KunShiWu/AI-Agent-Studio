
from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    """聊天请求数据模型。"""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="用户发送的消息",
    )


class TokenUsage(BaseModel):
    """Token 使用情况。"""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    """聊天响应数据模型。"""

    answer: str
    model: str
    usage: TokenUsage | None = None
