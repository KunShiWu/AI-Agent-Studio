from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from fastapi.exception_handlers import (
    request_validation_exception_handler,
)
from app.api.v1.agent_works import (
    router as agent_works_router,
)
from fastapi import FastAPI

from app.core.config import settings

from app.api.v1.chat import router as chat_router
from app.api.v1.tools import router as tools_router
from app.api.v1.agent import router as agent_router
from app.api.v1.skills import router as skills_router
from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session

from app.api.v1.auth import router as auth_router
app = FastAPI(
    title=settings.app_name,
    description="AI 智能体创作工作室后端服务",
    version=settings.app_version,
)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):

    if request.url.path.startswith(
        "/api/v1/auth/"
    ):

        return JSONResponse(
            status_code=422,
            content={
                "detail": (
                    "认证请求格式不正确，"
                    "请检查账号和密码格式"
                )
            },
        )

    return await request_validation_exception_handler(
        request,
        exc,
    )
@app.get(
    "/api/v1/health/database",
    tags=["health"],
)
async def database_health(
    session: AsyncSession = Depends(get_session),
):
    try:
        result = await session.execute(
            text("SELECT 1")
        )

        return {
            "status": "ok",
            "database": "postgresql",
            "connected": result.scalar_one() == 1,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="数据库连接失败",
        ) from exc

# 注册业务路由
app.include_router(chat_router)
app.include_router(tools_router)
app.include_router(agent_router)
app.include_router(skills_router)
app.include_router(auth_router)
app.include_router(agent_works_router)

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
