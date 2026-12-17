
from langchain_deepseek import ChatDeepSeek
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.config import settings


def main():
    if not settings.llm_api_key.get_secret_value():
        raise ValueError("请先在 .env 中配置 LLM_API_KEY")

    model = ChatDeepSeek(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        api_base=settings.llm_base_url,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        timeout=settings.llm_timeout,
        max_retries=settings.llm_max_retries,
        extra_body={
            "thinking": {
                "type": "disabled"
            }
        },
    )

    messages = [
        SystemMessage(
            content="你是一名面向小学生的人工智能科普老师，请使用简单易懂的中文回答。"
        ),
        HumanMessage(
            content="什么是AI智能体？请用100字以内进行解释。"
        ),
    ]

    print("正在调用大语言模型...")
    print(f"模型名称：{settings.llm_model}")

    response = model.invoke(messages)

    print("\n模型回答：")
    print(response.content)

    print("\nToken 使用情况：")
    print(response.usage_metadata)


if __name__ == "__main__":
    main()
