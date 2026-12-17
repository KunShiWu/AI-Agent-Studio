
import asyncio
import json
import math

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from tools.calculator import calculate


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


TEST_CASES = [
    ("25 + 36", 61),
    ("100 - 37", 63),
    ("12 * 15", 180),
    ("144 / 12", 12),
    ("(12 + 8) * 3", 60),
    ("2 ** 8", 256),
    ("17 // 5", 3),
    ("17 % 5", 2),
    ("1.5 * 2.4", 3.6),
    ("-5 + 12", 7),
    ("25 × 4", 100),
    ("100 ÷ 5", 20),
]


INVALID_CASES = [
    "",
    "10 / 0",
    "2 ** 1000000",
    "9999999999999 + 1",
    "abs(-10)",
    "x + 1",
    "[1, 2, 3]",
    "True + 1",
    "(-1) ** 0.5",
    "1 +" * 100 + "1",
]


def test_local():
    """直接测试 Python 计算函数。"""

    print("========== 本地计算测试 ==========")

    for expression, expected in TEST_CASES:

        result = calculate(expression)

        actual = result["result"]

        passed = math.isclose(
            actual,
            expected,
            rel_tol=1e-9,
            abs_tol=1e-9,
        )

        assert passed, (
            f"{expression} 计算结果错误：{actual}"
        )

        print(f"[PASS] {expression} = {actual}")

    print("\n========== 安全限制测试 ==========")

    for expression in INVALID_CASES:

        try:
            calculate(expression)

        except ValueError as exc:
            print(f"[PASS] 已拒绝 {expression[:30]!r}：{exc}")

        else:
            raise AssertionError(
                f"未能拒绝非法表达式：{expression}"
            )


async def test_mcp():
    """通过 MCP 协议测试计算器工具。"""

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

            assert "calculate" in tool_names

            for expression, expected in TEST_CASES:

                result = await session.call_tool(
                    "calculate",
                    arguments={
                        "expression": expression,
                    },
                )

                assert not result.isError

                data = result.structuredContent

                assert data is not None

                assert math.isclose(
                    data["result"],
                    expected,
                    rel_tol=1e-9,
                    abs_tol=1e-9,
                )

                print(
                    "[PASS]",
                    json.dumps(
                        data,
                        ensure_ascii=False,
                    ),
                )

            # 验证 MCP 工具异常响应
            error_result = await session.call_tool(
                "calculate",
                arguments={
                    "expression": "10 / 0",
                },
            )

            assert error_result.isError

            print("\n[PASS] MCP 异常处理正常")

    print("\n所有计算器测试通过！")


if __name__ == "__main__":
    test_local()
    asyncio.run(test_mcp())
