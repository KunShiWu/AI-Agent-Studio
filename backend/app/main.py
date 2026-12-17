
from fastapi import FastAPI

app = FastAPI(
    title="AI Agent Studio",
    description="AI 智能体创作工作室后端服务",
    version="0.1.0",
)


@app.get("/", tags=["系统"])
async def root():
    return {
        "name": "AI Agent Studio",
        "message": "欢迎使用 AI 智能体创作工作室",
        "version": "0.1.0",
    }


@app.get("/api/v1/health", tags=["系统"])
async def health_check():
    return {
        "status": "ok",
        "service": "backend",
    }
