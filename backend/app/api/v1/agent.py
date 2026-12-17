
import asyncio
import logging

from fastapi import APIRouter, HTTPException

from app.agent.factory import ForbiddenToolError

from app.schemas.agent import (
    AgentRunRequest,
    AgentRunResponse,
)

from app.services.agent_service import execute_agent


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/agent",
    tags=["智能体"],
)


@router.post(
    "/run",
    response_model=AgentRunResponse,
)
async def run_studio_agent(
    request: AgentRunRequest,
):
    """根据学生提供的配置动态运行智能体。"""

    try:
        return await asyncio.wait_for(
            execute_agent(request),
            timeout=90,
        )

    except ForbiddenToolError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except TimeoutError as exc:

        raise HTTPException(
            status_code=504,
            detail="智能体运行超时，请重新尝试。",
        ) from exc

    except Exception as exc:

        logger.error(
            "智能体运行失败，异常类型：%s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=502,
            detail="智能体服务暂时不可用，请稍后重试。",
        ) from exc
