
from mcp.server.fastmcp import FastMCP

from tools.calculator import calculate

from tools.creativity import (
    random_idea,
    random_character,
    roll_dice,
)

from tools.plant import (
    search_plant,
    list_plants,
    get_plant_quiz,
)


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


# 数学工具
mcp.add_tool(calculate)


# 创意工具
mcp.add_tool(random_idea)
mcp.add_tool(random_character)
mcp.add_tool(roll_dice)


# 植物百科工具
mcp.add_tool(search_plant)
mcp.add_tool(list_plants)
mcp.add_tool(get_plant_quiz)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
