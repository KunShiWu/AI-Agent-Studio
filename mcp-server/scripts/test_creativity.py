
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from tools.creativity import (
    random_idea,
    random_character,
    roll_dice,
)


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


def print_result(data):
    print(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        )
    )


def test_local():
    print("========== 本地工具测试 ==========")

    # 1. 随机灵感测试
    ideas = random_idea(
        category="story",
        count=3,
    )

    assert len(ideas["ideas"]) == 3

    assert all(
        item["category"] == "故事创作"
        for item in ideas["ideas"]
    )

    assert len({
        item["idea"]
        for item in ideas["ideas"]
    }) == 3

    print("\n[PASS] 随机灵感工具")
    print_result(ideas)

    # 2. 随机角色测试
    character = random_character(
        category="robot",
    )

    assert character["category"] == "机器人角色"

    assert all(
        character[key]
        for key in [
            "character",
            "personality",
            "ability",
            "goal",
        ]
    )

    print("\n[PASS] 随机角色工具")
    print_result(character)

    # 3. 随机骰子测试
    dice = roll_dice(
        sides=6,
        count=3,
    )

    assert len(dice["results"]) == 3

    assert all(
        1 <= value <= 6
        for value in dice["results"]
    )

    assert dice["total"] == sum(dice["results"])

    print("\n[PASS] 随机骰子工具")
    print_result(dice)


def test_invalid_inputs():
    print("\n========== 异常参数测试 ==========")

    cases = [
        (random_idea, {"count": 0}),
        (random_idea, {"count": 10}),
        (random_idea, {"category": "invalid"}),
        (random_character, {"category": "invalid"}),
        (roll_dice, {"sides": 1}),
        (roll_dice, {"sides": 1000}),
        (roll_dice, {"count": 0}),
        (roll_dice, {"count": 100}),
    ]

    for function, arguments in cases:
        try:
            function(**arguments)

        except ValueError as exc:
            print(
                f"[PASS] {function.__name__}"
                f" {arguments}: {exc}"
            )

        else:
            raise AssertionError(
                f"未能拒绝非法参数：{arguments}"
            )


async def test_mcp():
    print("\n========== MCP 调用测试 ==========")

    async with streamable_http_client(
        MCP_SERVER_URL
    ) as (read_stream, write_stream, _):

        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            await session.initialize()

            tools_result = await session.list_tools()

            tool_names = [
                tool.name
                for tool in tools_result.tools
            ]

            print("可用工具：", tool_names)

            expected_tools = {
                "get_server_info",
                "calculate",
                "random_idea",
                "random_character",
                "roll_dice",
            }

            assert expected_tools.issubset(
                set(tool_names)
            )

            test_cases = [
                (
                    "random_idea",
                    {
                        "category": "invention",
                        "count": 3,
                    },
                ),
                (
                    "random_character",
                    {
                        "category": "animal",
                    },
                ),
                (
                    "roll_dice",
                    {
                        "sides": 6,
                        "count": 2,
                    },
                ),
            ]

            for name, arguments in test_cases:

                result = await session.call_tool(
                    name,
                    arguments=arguments,
                )

                assert not result.isError

                data = result.structuredContent

                assert data is not None

                if name == "random_idea":
                    assert len(data["ideas"]) == 3
                    assert all(
                        item["category"] == "科技发明"
                        for item in data["ideas"]
                    )

                elif name == "random_character":
                    assert data["category"] == "动物角色"
                    assert data["character"]

                elif name == "roll_dice":
                    assert len(data["results"]) == 2
                    assert all(
                        1 <= value <= 6
                        for value in data["results"]
                    )
                    assert data["total"] == sum(
                        data["results"]
                    )

                print(f"\n[PASS] {name}")
                print_result(data)

            # MCP 异常参数测试
            invalid_result = await session.call_tool(
                "roll_dice",
                arguments={
                    "sides": 1,
                    "count": 2,
                },
            )

            assert invalid_result.isError

            print("\n[PASS] MCP异常参数处理正常")

    print("\n所有创意工具测试通过！")


if __name__ == "__main__":
    test_local()
    test_invalid_inputs()
    asyncio.run(test_mcp())
