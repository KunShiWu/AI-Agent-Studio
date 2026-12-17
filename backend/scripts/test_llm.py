
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.config import settings
from app.llm.provider import get_chat_model


def main():
    model = get_chat_model()

    messages = [
        SystemMessage(
            content="你是一名面向小学生的人工智能科普老师，请使用简单易懂的中文回答。"
        ),
        HumanMessage(
            content="什么是MCP？请用小学生能够理解的方式解释。"
        ),
    ]

    print("正在调用大语言模型...")
    print(f"模型服务商：{settings.llm_provider}")
    print(f"模型名称：{settings.llm_model}")

    response = model.invoke(messages)

    print("\n模型回答：")
    print(response.content)

    print("\nToken 使用情况：")
    print(response.usage_metadata)

    print("\n模型实例缓存测试：")
    model_again = get_chat_model()
    print(f"是否复用同一个模型实例：{model is model_again}")


if __name__ == "__main__":
    main()
