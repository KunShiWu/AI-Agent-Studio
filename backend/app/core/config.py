
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    # 项目基础配置
    app_name: str = "AI Agent Studio"
    app_version: str = "0.1.0"
    app_env: str = "development"

    # 大语言模型配置
    llm_provider: str = "deepseek"
    llm_model: str = "deepseek-flash"
    llm_base_url: str = "https://api.deepseek.com"
    llm_api_key: SecretStr = SecretStr("")
    llm_temperature: float = 0.7
    llm_max_tokens: int = 2048
    llm_timeout: int = 60
    llm_max_retries: int = 2
    # MCP Server 配置
    mcp_server_url: str = "http://127.0.0.1:8001/mcp"
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
