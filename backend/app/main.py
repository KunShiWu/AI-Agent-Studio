
from fastapi import FastAPI

from app.core.config import settings

from app.api.v1.chat import router as chat_router
from app.api.v1.tools import router as tools_router
from app.api.v1.agent import router as agent_router
from app.api.v1.skills import router as skills_router

app = FastAPI(
    title=settings.app_name,
    description="AI 智能体创作工作室后端服务",
    version=settings.app_version,
)


# 注册业务路由
app.include_router(chat_router)
app.include_router(tools_router)
app.include_router(agent_router)
app.include_router(skills_router)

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
