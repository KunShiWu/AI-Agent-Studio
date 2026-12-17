
import asyncio
import json

from langchain_core.messages import ToolMessage

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES

from app.mcp_client.manager import (
    discover_tools,
    get_available_tools,
    get_selected_tools,
)


def extract_result(message: ToolMessage) -> dict:
    """从LangChain工具消息中读取JSON结果。"""

    artifact = message.artifact

    if isinstance(artifact, dict):
        structured = artifact.get("structured_content")

        if isinstance(structured, dict):
            return structured

    content = message.content

    if isinstance(content, str):
        return json.loads(content)

    for block in content:
        if (
            isinstance(block, dict)
            and block.get("type") == "text"
        ):
            try:
                data = json.loads(block["text"])

                if isinstance(data, dict):
                    return data

            except (ValueError, KeyError):
                continue

    raise AssertionError(
        f"未找到有效的JSON工具结果：{content!r}"
    )


async def call_tool(tool, arguments: dict) -> dict:
    """通过LangChain工具对象调用MCP工具。"""

    response = await tool.ainvoke(
        {
            "type": "tool_call",
            "id": f"test_{tool.name}",
            "name": tool.name,
            "args": arguments,
        }
    )

    assert isinstance(response, ToolMessage)
    assert response.status == "success", response.content

    return extract_result(response)


async def main():

    print("========== MCP工具发现测试 ==========")

    all_tools = await discover_tools()

    all_names = {
        tool.name
        for tool in all_tools
    }

    print("发现工具数量：", len(all_tools))

    for tool in all_tools:
        print(f" - {tool.name}")

    assert "get_server_info" in all_names
    assert ALLOWED_TOOL_NAMES.issubset(all_names)

    print("[PASS] MCP工具发现正常")

    print("\n========== 工具白名单测试 ==========")

    available_tools = await get_available_tools()

    available_names = {
        tool.name
        for tool in available_tools
    }

    assert available_names == ALLOWED_TOOL_NAMES
    assert "get_server_info" not in available_names

    print("教学工具数量：", len(available_tools))
    print("[PASS] 工具白名单过滤正常")

    print("\n========== 工具选择测试 ==========")

    selected_tools = await get_selected_tools(
        [
            "calculate",
            "search_plant",
            "random_idea",
        ]
    )

    selected_names = [
        tool.name
        for tool in selected_tools
    ]

    assert selected_names == [
        "calculate",
        "search_plant",
        "random_idea",
    ]

    print("已选择工具：", selected_names)
    print("[PASS] 工具选择正常")

    empty_tools = await get_selected_tools([])

    assert empty_tools == []

    print("[PASS] 空工具配置正常")

    print("\n========== 工具权限测试 ==========")

    try:
        await get_selected_tools(
            ["get_server_info"]
        )

    except ValueError as exc:
        print("[PASS] 已拒绝未授权工具：", exc)

    else:
        raise AssertionError("未能拒绝未授权工具")

    print("\n========== LangChain工具调用测试 ==========")

    tool_map = {
        tool.name: tool
        for tool in selected_tools
    }

    # 1. 数学计算
    result = await call_tool(
        tool_map["calculate"],
        {"expression": "(12 + 8) * 3"},
    )

    assert result["result"] == 60

    print("[PASS] 数学计算：", result)

    # 2. 植物百科
    result = await call_tool(
        tool_map["search_plant"],
        {"plant_name": "仙人掌"},
    )

    assert result["found"] is True
    assert result["plant"]["name"] == "仙人掌"

    print("[PASS] 植物百科：", result)

    # 3. 创作灵感
    result = await call_tool(
        tool_map["random_idea"],
        {"category": "story", "count": 2},
    )

    assert len(result["ideas"]) == 2

    print("[PASS] 创作灵感：", result)

    print("\n所有MCP Client集成测试通过！")


if __name__ == "__main__":
    asyncio.run(main())
