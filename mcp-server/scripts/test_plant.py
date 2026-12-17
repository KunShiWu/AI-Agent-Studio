
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from tools.plant import (
    search_plant,
    list_plants,
    get_plant_quiz,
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

    # 1. 中文名称查询
    result = search_plant("仙人掌")

    assert result["found"] is True
    assert result["plant"]["name"] == "仙人掌"

    print("[PASS] 中文名称查询")

    # 2. 英文名称查询
    result = search_plant("Bamboo")

    assert result["found"] is True
    assert result["plant"]["name"] == "竹子"

    print("[PASS] 英文名称查询")

    # 3. 别名查询
    result = search_plant("莲花")

    assert result["found"] is True
    assert result["plant"]["name"] == "荷花"

    print("[PASS] 植物别名查询")

    # 4. 查询不存在的植物
    result = search_plant("苹果树")

    assert result["found"] is False

    print("[PASS] 未收录植物查询")

    # 5. 获取全部植物
    result = list_plants()

    assert result["count"] == 6

    print("[PASS] 全部植物列表")

    # 6. 分类查询
    result = list_plants("tree")

    assert result["count"] == 2

    assert all(
        plant["category"] == "树木"
        for plant in result["plants"]
    )

    print("[PASS] 植物分类查询")

    # 7. 随机题目
    result = get_plant_quiz(3)

    assert result["count"] == 3

    assert len({
        question["id"]
        for question in result["questions"]
    }) == 3

    for question in result["questions"]:
        assert question["answer"] in question["options"]
        assert question["explanation"]

    print("[PASS] 植物趣味问答")


def test_invalid_inputs():
    print("\n========== 异常参数测试 ==========")

    cases = [
        (search_plant, {"plant_name": ""}),
        (search_plant, {"plant_name": "a" * 51}),
        (list_plants, {"category": "invalid"}),
        (get_plant_quiz, {"count": 0}),
        (get_plant_quiz, {"count": 10}),
    ]

    for function, arguments in cases:

        try:
            function(**arguments)

        except ValueError as exc:
            print(f"[PASS] {function.__name__}: {exc}")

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

            tool_names = {
                tool.name
                for tool in tools_result.tools
            }

            expected_tools = {
                "get_server_info",
                "calculate",
                "random_idea",
                "random_character",
                "roll_dice",
                "search_plant",
                "list_plants",
                "get_plant_quiz",
            }

            assert expected_tools.issubset(tool_names)

            print("可用工具：", sorted(tool_names))

            cases = [
                (
                    "search_plant",
                    {"plant_name": "仙人掌"},
                ),
                (
                    "search_plant",
                    {"plant_name": "苹果树"},
                ),
                (
                    "list_plants",
                    {"category": "tree"},
                ),
                (
                    "get_plant_quiz",
                    {"count": 2},
                ),
            ]

            for name, arguments in cases:

                result = await session.call_tool(
                    name,
                    arguments=arguments,
                )

                assert not result.isError, (
                    result.model_dump_json()
                )

                data = result.structuredContent

                assert data is not None, (
                    result.model_dump_json()
                )

                if name == "search_plant":

                    expected_found = (
                        arguments["plant_name"] == "仙人掌"
                    )

                    assert data["found"] == expected_found

                    if expected_found:
                        assert data["plant"]["name"] == "仙人掌"

                elif name == "list_plants":
                    assert data["count"] == 2

                    assert all(
                        plant["category"] == "树木"
                        for plant in data["plants"]
                    )

                elif name == "get_plant_quiz":
                    assert data["count"] == 2
                    assert len(data["questions"]) == 2

                    for question in data["questions"]:
                        assert (
                            question["answer"]
                            in question["options"]
                        )

                print(f"\n[PASS] {name}")
                print_result(data)

            # 异常参数验证
            result = await session.call_tool(
                "get_plant_quiz",
                arguments={"count": 0},
            )

            assert result.isError

            print("\n[PASS] MCP异常参数处理正常")

    print("\n所有植物百科工具测试通过！")


if __name__ == "__main__":
    test_local()
    test_invalid_inputs()
    asyncio.run(test_mcp())
