
from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_deepseek import ChatDeepSeek

from app.core.config import settings


def _create_deepseek_model() -> BaseChatModel:
    """创建 DeepSeek 聊天模型。"""

    if not settings.llm_api_key.get_secret_value():
        raise ValueError("请先在 .env 中配置 LLM_API_KEY")

    return ChatDeepSeek(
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


@lru_cache(maxsize=1)
def get_chat_model() -> BaseChatModel:
    """根据项目配置获取聊天模型。"""

    provider = settings.llm_provider.strip().lower()

    if provider == "deepseek":
        return _create_deepseek_model()

    raise ValueError(
        f"暂不支持的大模型服务商：{provider}"
    )
