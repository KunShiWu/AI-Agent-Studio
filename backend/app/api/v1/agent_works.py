from collections.abc import Awaitable
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status,
)

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.dependencies.auth import get_current_user
from app.models import User

from app.schemas.agent_work import (
    AgentWorkSaveRequest,
    AgentWorkResponse,
)

from app.services.agent_work_service import (
    AgentWorkService,
    AgentWorkNotFoundError,
    AgentWorkValidationError,
)

from app.skills.loader import SkillLoadError

from app.skills.resolver import (
    InvalidSkillSelectionError,
)


router = APIRouter(
    prefix="/api/v1/agents",
    tags=["agent-works"],
)


DbSession = Annotated[
    AsyncSession,
    Depends(get_session),
]

CurrentUser = Annotated[
    User,
    Depends(get_current_user),
]

T = TypeVar("T")


async def execute_operation(
    session: AsyncSession,
    operation: Awaitable[T],
    *,
    commit: bool = False,
) -> T:

    try:

        result = await operation

        if commit:
            await session.commit()

        return result

    except AgentWorkNotFoundError as exc:

        await session.rollback()

        raise HTTPException(
            status_code=404,
            detail="智能体不存在或无权访问",
            headers={
                "Cache-Control": "no-store"
            },
        ) from exc

    except (
        AgentWorkValidationError,
        InvalidSkillSelectionError,
    ) as exc:

        await session.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except SkillLoadError as exc:

        await session.rollback()

        raise HTTPException(
            status_code=503,
            detail="技能暂时不可用",
        ) from exc

    except SQLAlchemyError as exc:

        await session.rollback()

        raise HTTPException(
            status_code=500,
            detail="数据库操作失败",
        ) from exc


# 1. 创建智能体

@router.post(
    "",
    response_model=AgentWorkResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_agent_work(

    data: AgentWorkSaveRequest,

    current_user: CurrentUser,

    session: DbSession,

    response: Response,

) -> AgentWorkResponse:

    service = AgentWorkService(session)

    result = await execute_operation(
        session,
        service.create(
            current_user.id,
            data,
        ),
        commit=True,
    )

    response.headers["Cache-Control"] = "no-store"

    return result


# 2. 查询我的智能体列表

@router.get(
    "",
    response_model=list[AgentWorkResponse],
)
async def list_agent_works(

    current_user: CurrentUser,

    session: DbSession,

    response: Response,

    offset: Annotated[
        int,
        Query(ge=0),
    ] = 0,

    limit: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 20,

) -> list[AgentWorkResponse]:

    service = AgentWorkService(session)

    result = await execute_operation(
        session,
        service.list_for_owner(
            current_user.id,
            offset=offset,
            limit=limit,
        ),
    )

    response.headers["Cache-Control"] = "no-store"

    return result


# 3. 查询指定智能体

@router.get(
    "/{agent_id}",
    response_model=AgentWorkResponse,
)
async def get_agent_work(

    agent_id: UUID,

    current_user: CurrentUser,

    session: DbSession,

    response: Response,

) -> AgentWorkResponse:

    service = AgentWorkService(session)

    result = await execute_operation(
        session,
        service.get(
            current_user.id,
            agent_id,
        ),
    )

    response.headers["Cache-Control"] = "no-store"

    return result


# 4. 修改智能体

@router.put(
    "/{agent_id}",
    response_model=AgentWorkResponse,
)
async def update_agent_work(

    agent_id: UUID,

    data: AgentWorkSaveRequest,

    current_user: CurrentUser,

    session: DbSession,

    response: Response,

) -> AgentWorkResponse:

    service = AgentWorkService(session)

    result = await execute_operation(
        session,
        service.update(
            current_user.id,
            agent_id,
            data,
        ),
        commit=True,
    )

    response.headers["Cache-Control"] = "no-store"

    return result


# 5. 删除智能体

@router.delete(
    "/{agent_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_agent_work(

    agent_id: UUID,

    current_user: CurrentUser,

    session: DbSession,

) -> Response:

    service = AgentWorkService(session)

    await execute_operation(
        session,
        service.delete(
            current_user.id,
            agent_id,
        ),
        commit=True,
    )

    return Response(
        status_code=204,
        headers={
            "Cache-Control": "no-store"
        },
    )