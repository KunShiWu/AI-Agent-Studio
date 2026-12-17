
from typing import Any

from pydantic import BaseModel


class ToolInfo(BaseModel):
    """工具详细信息。"""

    name: str
    display_name: str
    description: str
    summary: str
    category: str
    icon: str
    input_schema: dict[str, Any]


class ToolListResponse(BaseModel):
    """工具列表响应。"""

    count: int
    tools: list[ToolInfo]
