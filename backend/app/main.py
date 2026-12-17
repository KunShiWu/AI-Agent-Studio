
from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="AI 智能体创作工作室后端服务",
    version=settings.app_version,
)


@app.get("/", tags=["系统"])
async def root():
    return {
        "name": settings.app_name,
        "message": "欢迎使用 AI 智能体创作工作室",
        "version": settings.app_version,
        "environment": settings.app_env,
    }


@app.get("/api/v1/health", tags=["系统"])
async def health_check():
    return {
        "status": "ok",
        "service": "backend",
    }
