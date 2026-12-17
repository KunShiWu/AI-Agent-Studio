
import asyncio
import json

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


async def main():
    print("正在连接MCP服务器...")

    async with streamable_http_client(
        MCP_SERVER_URL
    ) as (read_stream, write_stream, _):

        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            # 1. 初始化连接
            await session.initialize()

            print("MCP服务器连接成功")

            # 2. 获取工具列表
            tools_result = await session.list_tools()

            print("\n可用工具列表：")

            for tool in tools_result.tools:
                print(f"工具名称：{tool.name}")
                print(f"工具描述：{tool.description}")
                print("输入参数：")

                print(
                    json.dumps(
                        tool.inputSchema,
                        ensure_ascii=False,
                        indent=2,
                    )
                )

            # 3. 调用指定工具
            print("\n正在调用 get_server_info 工具...")

            result = await session.call_tool(
                "get_server_info",
                arguments={},
            )

            if result.isError:
                raise RuntimeError("MCP工具调用失败")

            # 4. 输出工具执行结果
            print("\n工具执行结果：")

            print(
                result.model_dump_json(
                    indent=2
                )
            )


if __name__ == "__main__":
    asyncio.run(main())
