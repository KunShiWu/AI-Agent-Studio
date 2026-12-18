
import asyncio
import logging
from fastapi import Depends

from app.dependencies.auth import (
    require_authenticated_request,
)
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.auth import (
    require_authenticated_request,
)
from fastapi.responses import StreamingResponse

from app.agent.factory import ForbiddenToolError

from app.schemas.agent import (
    AgentRunRequest,
    AgentRunResponse,
)

from app.services.agent_service import execute_agent

from app.services.agent_stream_service import (
    stream_configured_agent,
)
from app.skills.resolver import InvalidSkillSelectionError
from app.skills.loader import SkillLoadError
from app.agent.factory import (
    prepare_agent,
    build_student_prompt,
)

from app.schemas.agent import (
    AgentConfig,
    AgentPreviewResponse,
)
logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/agent",
    tags=["智能体"],
    dependencies=[
        Depends(require_authenticated_request)
    ],
)


@router.post(
    "/run",
    response_model=AgentRunResponse,
)
async def run_studio_agent(
    request: AgentRunRequest,
):
    """根据配置运行智能体并返回完整结果。"""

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
    except InvalidSkillSelectionError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except SkillLoadError as exc:

        raise HTTPException(
            status_code=503,
            detail="技能加载失败，请稍后重试。",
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


@router.post(
    "/stream",
    response_class=StreamingResponse,
)
async def stream_studio_agent(
    request: AgentRunRequest,
):
    """根据配置运行智能体并返回SSE事件流。"""

    return StreamingResponse(
        stream_configured_agent(request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )
@router.post(
    "/preview",
    response_model=AgentPreviewResponse,
)
async def preview_studio_agent(
    config: AgentConfig,
) -> AgentPreviewResponse:

    try:
        prepared = await prepare_agent(config)

        prompt_preview = build_student_prompt(
            config=config,
            enabled_tools=prepared.enabled_tools,
            loaded_skills=prepared.loaded_skills,
        )

        return AgentPreviewResponse(
            agent_name=config.name,
            prompt_preview=prompt_preview,
            enabled_tools=prepared.enabled_tools,
            loaded_skills=prepared.loaded_skills,
        )

    except (
        ForbiddenToolError,
        InvalidSkillSelectionError,
    ) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except SkillLoadError as exc:
        raise HTTPException(
            status_code=503,
            detail="技能暂时不可用",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="暂时无法解析智能体配置",
        ) from exc
