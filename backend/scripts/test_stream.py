
import asyncio

from app.services.chat_service import stream_chat


async def main():
    message = "请详细介绍什么是AI智能体，并举三个生活中的例子。"

    print("开始测试流式聊天...\n")

    async for event in stream_chat(message):
        print(event, end="", flush=True)

    print("\n流式测试结束")


if __name__ == "__main__":
    asyncio.run(main())
