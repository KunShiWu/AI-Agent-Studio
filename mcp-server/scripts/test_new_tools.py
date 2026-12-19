import asyncio
import sys

from tools.math_practice import (
    convert_units,
    generate_math_question,
)

from tools.learning import (
    search_animal,
    search_english_word,
)

from tools.creativity import random_story_scene


def test_local():

    # 1. 单位换算
    assert convert_units(
        2.5, "m", "cm"
    )["result"] == "250"

    assert convert_units(
        3, "kg", "g"
    )["result"] == "3000"

    # 2. 随机出题
    for difficulty in (
        "easy",
        "medium",
        "hard",
    ):

        result = generate_math_question(
            difficulty,
            "divide",
            5,
        )

        assert len(result["questions"]) == 5

        for question in result["questions"]:

            a, symbol, b = (
                question["expression"].split()
            )

            assert symbol == "/"
            assert int(b) > 0
            assert int(a) % int(b) == 0
            assert "answer" not in question

    # 3. 动物知识查询
    assert search_animal("PANDA")["found"]

    assert not search_animal(
        "不存在的动物"
    )["found"]

    # 4. 英语单词查询
    assert search_english_word(
        "APPLE"
    )["entry"]["meaning"] == "苹果"

    assert not search_english_word(
        "not-in-library"
    )["found"]

    # 5. 故事场景
    assert random_story_scene(
        "space"
    )["theme"] == "space"

    # 6. 异常参数
    cases = [
        (convert_units, (1, "m", "kg")),
        (convert_units, (-1, "m", "cm")),
        (
            generate_math_question,
            ("easy", "mixed", 6),
        ),
        (search_animal, ("",)),
        (search_english_word, ("",)),
        (random_story_scene, ("invalid",)),
    ]

    for function, arguments in cases:

        try:
            function(*arguments)

        except ValueError:
            pass

        else:
            raise AssertionError(
                f"{function.__name__} 未拒绝非法参数"
            )

    print("[PASS] 五个新工具本地测试通过")


async def test_mcp():

    from mcp import ClientSession

    from mcp.client.streamable_http import (
        streamable_http_client,
    )

    cases = {
        "convert_units": {
            "value": 2.5,
            "from_unit": "m",
            "to_unit": "cm",
        },

        "generate_math_question": {
            "operation": "divide",
            "count": 3,
        },

        "search_animal": {
            "animal_name": "大熊猫",
        },

        "search_english_word": {
            "word": "apple",
        },

        "random_story_scene": {
            "theme": "space",
        },
    }

    async with streamable_http_client(
        "http://127.0.0.1:8001/mcp"
    ) as (read_stream, write_stream, _):

        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            await session.initialize()

            tools = await session.list_tools()

            assert cases.keys() <= {
                tool.name
                for tool in tools.tools
            }

            for name, arguments in cases.items():

                result = await session.call_tool(
                    name,
                    arguments=arguments,
                )

                assert not result.isError, result

                data = result.structuredContent

                assert data is not None

                print(f"[PASS] MCP {name}: {data}")

            invalid = await session.call_tool(
                "convert_units",
                arguments={
                    "value": 1,
                    "from_unit": "m",
                    "to_unit": "kg",
                },
            )

            assert invalid.isError

            print(
                "[PASS] MCP 拒绝不合法的单位换算"
            )


if __name__ == "__main__":

    test_local()

    if "--mcp" in sys.argv:
        asyncio.run(test_mcp())