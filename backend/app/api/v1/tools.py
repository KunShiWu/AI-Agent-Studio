
import logging
from fastapi import Depends

from app.dependencies.auth import (
    require_authenticated_request,
)
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.auth import (
    require_authenticated_request,
)
from langchain_core.tools import BaseTool

from app.mcp_client.catalog import TOOL_CATALOG
from app.mcp_client.manager import get_available_tools
from app.schemas.tool import ToolInfo, ToolListResponse


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1",
    tags=["工具"],
    dependencies=[
    Depends(require_authenticated_request)
],
)


def get_input_schema(tool: BaseTool) -> dict:
    """获取工具的JSON Schema。"""

    schema = tool.args_schema

    if isinstance(schema, dict):
        return schema

    return tool.get_input_schema().model_json_schema()


@router.get(
    "/tools",
    response_model=ToolListResponse,
)
async def list_tools():
    """获取平台允许使用的全部MCP工具。"""

    try:
        tools = await get_available_tools()

        results = []

        for tool in tools:

            metadata = TOOL_CATALOG[tool.name]

            results.append(
                ToolInfo(
                    name=tool.name,
                    display_name=metadata["display_name"],
                    description=tool.description,
                    summary=metadata["summary"],
                    category=metadata["category"],
                    icon=metadata["icon"],
                    input_schema=get_input_schema(tool),
                )
            )

        return ToolListResponse(
            count=len(results),
            tools=results,
        )

    except Exception as exc:

        logger.error(
            "获取MCP工具失败，异常类型：%s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=503,
            detail="工具服务暂时不可用，请稍后重试。",
        ) from exc
