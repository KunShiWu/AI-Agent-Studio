
from mcp.server.fastmcp import FastMCP

from tools.calculator import calculate


mcp = FastMCP(
    name="AI Agent Studio Tools",
    instructions="为AI智能体创作工作室提供公共工具服务。",
    host="127.0.0.1",
    port=8001,
    stateless_http=True,
    json_response=True,
)


@mcp.tool()
def get_server_info() -> dict[str, str]:
    """获取AI智能体创作工作室MCP服务器的基本信息。"""

    return {
        "name": "AI Agent Studio Tools",
        "version": "0.1.0",
        "status": "online",
        "message": "MCP服务器运行正常",
    }


# 注册数学计算工具
mcp.add_tool(calculate)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
