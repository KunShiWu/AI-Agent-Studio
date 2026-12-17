
import asyncio

from langchain_core.messages import AIMessage, ToolMessage

from app.agent.runtime import (
    create_studio_agent,
    run_agent,
)

from app.mcp_client.manager import get_available_tools

from app.services.chat_service import (
    DEFAULT_SYSTEM_PROMPT,
    extract_text,
)

from scripts.test_mcp_client import extract_result


AGENT_SYSTEM_PROMPT = DEFAULT_SYSTEM_PROMPT + """

你可以使用工作室提供的MCP工具。

请遵循以下工具使用要求：

1. 根据用户提出的任务，自主选择合适的工具。
2. 涉及数学计算时，优先调用计算器。
3. 查询植物资料时，使用植物百科工具。
4. 获取随机创作灵感时，使用随机灵感工具。
5. 不得编造工具执行结果。
6. 如果需要多个工具，可以依次或并行调用。
7. 根据真实工具结果生成最终回答。
8. 如果工具调用失败，应如实说明。
"""


TEST_CASES = [
    {
        "message": "请使用计算工具计算 (25+36)*7 等于多少。",
        "expected_tools": ["calculate"],
    },
    {
        "message": "请查询工作室知识库中仙人掌的资料。",
        "expected_tools": ["search_plant"],
    },
    {
        "message": "请从创作素材库中随机获取两个故事创作灵感。",
        "expected_tools": ["random_idea"],
    },
    {
        "message": "请随机生成一个机器人故事角色。",
        "expected_tools": ["random_character"],
    },
    {
        "message": "请列出植物知识库中树木类别的全部植物。",
        "expected_tools": ["list_plants"],
    },
    {
        "message": (
            "请查询仙人掌的生长环境，"
            "同时帮我计算25乘以7等于多少。"
        ),
        "expected_tools": [
            "search_plant",
            "calculate",
        ],
    },
]


def print_agent_messages(messages):
    """打印Agent执行过程。"""

    for message in messages:

        if isinstance(message, AIMessage):

            if message.tool_calls:

                for call in message.tool_calls:
                    print("\n[工具调用请求]")
                    print("工具名称：", call["name"])
                    print("工具参数：", call["args"])
                    print("调用编号：", call["id"])

            else:
                print("\n[模型回答]")
                print(extract_text(message.content))

        elif isinstance(message, ToolMessage):

            print("\n[工具执行结果]")
            print("工具名称：", message.name)
            print("调用编号：", message.tool_call_id)
            print("执行状态：", message.status)
            print("返回内容：", message.content)


async def test_case(agent, case):

    print("\n" + "=" * 50)
    print("用户问题：", case["message"])
    print("预期工具：", case["expected_tools"])

    result = await run_agent(
        agent,
        case["message"],
    )

    messages = result["messages"]

    print_agent_messages(messages)

    # 获取模型发起的工具调用请求
    tool_calls = [
        call
        for message in messages
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]

    called_names = {
        call["name"]
        for call in tool_calls
    }

    # 获取实际执行成功的工具消息
    successful_messages = [
        message
        for message in messages
        if isinstance(message, ToolMessage)
        and message.status == "success"
    ]

    successful_names = {
        message.name
        for message in successful_messages
    }

    expected_names = set(case["expected_tools"])

    # 验证模型是否发起了预期工具调用
    assert expected_names.issubset(called_names), (
        f"模型未发起预期工具调用：{expected_names}"
    )

    # 验证工具是否实际执行成功
    assert expected_names.issubset(successful_names), (
        f"工具执行失败：{expected_names - successful_names}"
    )

    # 验证工具请求与执行结果是否对应
    call_ids = {
        call["id"]
        for call in tool_calls
    }

    for message in successful_messages:
        assert message.tool_call_id in call_ids

    # 验证最终回答
    assert isinstance(messages[-1], AIMessage)

    assert not messages[-1].tool_calls

    final_answer = extract_text(
        messages[-1].content
    )

    assert final_answer.strip()

    # 验证部分工具的实际返回结果
    for message in successful_messages:

        data = extract_result(message)

        if message.name == "calculate":

            expected = (
                175
                if len(expected_names) > 1
                else 427
            )

            assert data["result"] == expected

            assert str(expected) in final_answer

        elif message.name == "search_plant":

            assert data["found"] is True

            assert data["plant"]["name"] == "仙人掌"

        elif message.name == "random_idea":

            assert data["count"] == 2

            assert len(data["ideas"]) == 2

        elif message.name == "random_character":

            assert data["category"] == "机器人角色"

            assert data["character"]

        elif message.name == "list_plants":

            assert data["count"] == 2

            assert all(
                plant["category"] == "树木"
                for plant in data["plants"]
            )

    print("\n[PASS] 模型自主调用工具成功")
    print("实际调用工具：", sorted(called_names))


async def main():

    print("正在获取MCP工具...")

    tools = await get_available_tools()

    print("可用教学工具数量：", len(tools))

    for tool in tools:
        print(f" - {tool.name}")

    assert len(tools) == 7

    assert "get_server_info" not in {
        tool.name
        for tool in tools
    }

    print("\n正在创建MCP Agent...")

    agent = create_studio_agent(
        tools=tools,
        system_prompt=AGENT_SYSTEM_PROMPT,
    )

    print("Agent创建成功")

    for case in TEST_CASES:
        await test_case(agent, case)

    print("\n所有Agent与MCP集成测试通过！")


if __name__ == "__main__":
    asyncio.run(main())
