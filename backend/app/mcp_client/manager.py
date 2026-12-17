
from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from app.core.config import settings
from app.mcp_client.catalog import ALLOWED_TOOL_NAMES


def create_mcp_client() -> MultiServerMCPClient:
    """创建MCP客户端。"""

    return MultiServerMCPClient(
        {
            "studio_tools": {
                "transport": "streamable_http",
                "url": settings.mcp_server_url,
            }
        }
    )


async def discover_tools() -> list[BaseTool]:
    """发现MCP服务器提供的全部工具。"""

    client = create_mcp_client()

    return await client.get_tools()


async def get_available_tools() -> list[BaseTool]:
    """获取平台白名单内的教学工具。"""

    tools = await discover_tools()

    return [
        tool
        for tool in tools
        if tool.name in ALLOWED_TOOL_NAMES
    ]


async def get_selected_tools(
    tool_names: list[str],
) -> list[BaseTool]:
    """根据智能体配置获取指定的工具。"""

    if not tool_names:
        return []

    selected_names = set(tool_names)

    # 检查是否选择了白名单之外的工具
    forbidden_names = (
        selected_names - ALLOWED_TOOL_NAMES
    )

    if forbidden_names:
        raise ValueError(
            "包含未授权工具："
            + ", ".join(sorted(forbidden_names))
        )

    tools = await get_available_tools()

    tool_map = {
        tool.name: tool
        for tool in tools
    }

    # 检查服务器是否实际提供这些工具
    missing_names = selected_names - tool_map.keys()

    if missing_names:
        raise ValueError(
            "MCP服务器缺少工具："
            + ", ".join(sorted(missing_names))
        )

    # 去除重复工具，并保留选择顺序
    return [
        tool_map[name]
        for name in dict.fromkeys(tool_names)
    ]
