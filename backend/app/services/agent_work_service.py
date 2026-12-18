import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES
from app.models import AgentWork, User

from app.schemas.agent import AgentConfig
from app.schemas.agent_work import (
    AgentWorkSaveRequest,
    AgentWorkResponse,
)

from app.skills.resolver import resolve_skills


class AgentWorkNotFoundError(ValueError):
    pass


class AgentWorkValidationError(ValueError):
    pass


class AgentWorkService:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def _validate_config(
        self,
        config: AgentConfig,
    ) -> AgentConfig:

        forbidden_tools = (
            set(config.tool_names)
            - ALLOWED_TOOL_NAMES
        )

        if forbidden_tools:
            raise AgentWorkValidationError(
                "包含未授权工具："
                + "、".join(sorted(forbidden_tools))
            )

        tool_names = list(
            dict.fromkeys(config.tool_names)
        )

        await asyncio.to_thread(
            resolve_skills,
            config.skills,
            tool_names,
        )

        return config.model_copy(
            update={
                "tool_names": tool_names,
            }
        )

    @staticmethod
    def _to_response(
        work: AgentWork,
    ) -> AgentWorkResponse:

        config = AgentConfig(
            name=work.name,
            role=work.role,
            system_prompt=work.system_prompt,
            tool_names=work.tool_names,
            skills=work.skills,
        )

        return AgentWorkResponse(
            id=work.id,
            config=config,
            creation_mode=work.creation_mode,
            created_at=work.created_at,
            updated_at=work.updated_at,
        )

    async def _get_owned_work(
        self,
        owner_id: UUID,
        agent_id: UUID,
    ) -> AgentWork:

        statement = select(AgentWork).where(
            AgentWork.id == agent_id,
            AgentWork.owner_id == owner_id,
        )

        result = await self.session.execute(
            statement
        )

        work = result.scalar_one_or_none()

        if work is None:
            raise AgentWorkNotFoundError(
                "智能体不存在或无权访问"
            )

        return work

    async def create(
        self,
        owner_id: UUID,
        data: AgentWorkSaveRequest,
    ) -> AgentWorkResponse:

        owner = await self.session.get(
            User,
            owner_id,
        )

        if owner is None or not owner.is_active:
            raise AgentWorkValidationError(
                "用户不存在或已停用"
            )

        config = await self._validate_config(
            data.config
        )

        work = AgentWork(
            owner_id=owner_id,
            name=config.name,
            role=config.role,
            system_prompt=config.system_prompt,
            tool_names=config.tool_names,
            skills=[
                skill.model_dump(mode="json")
                for skill in config.skills
            ],
            creation_mode=data.creation_mode,
        )

        self.session.add(work)

        await self.session.flush()
        await self.session.refresh(work)

        return self._to_response(work)

    async def get(
        self,
        owner_id: UUID,
        agent_id: UUID,
    ) -> AgentWorkResponse:

        work = await self._get_owned_work(
            owner_id,
            agent_id,
        )

        return self._to_response(work)

    async def list_for_owner(
        self,
        owner_id: UUID,
        offset: int = 0,
        limit: int = 20,
    ) -> list[AgentWorkResponse]:

        if offset < 0 or not 1 <= limit <= 100:
            raise AgentWorkValidationError(
                "分页参数不正确"
            )

        statement = (
            select(AgentWork)
            .where(
                AgentWork.owner_id == owner_id
            )
            .order_by(
                AgentWork.updated_at.desc(),
                AgentWork.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(
            statement
        )

        return [
            self._to_response(work)
            for work in result.all()
        ]

    async def update(
        self,
        owner_id: UUID,
        agent_id: UUID,
        data: AgentWorkSaveRequest,
    ) -> AgentWorkResponse:

        work = await self._get_owned_work(
            owner_id,
            agent_id,
        )

        config = await self._validate_config(
            data.config
        )

        work.name = config.name
        work.role = config.role
        work.system_prompt = config.system_prompt
        work.tool_names = config.tool_names

        work.skills = [
            skill.model_dump(mode="json")
            for skill in config.skills
        ]

        work.creation_mode = data.creation_mode

        await self.session.flush()
        await self.session.refresh(work)

        return self._to_response(work)

    async def delete(
        self,
        owner_id: UUID,
        agent_id: UUID,
    ) -> None:

        work = await self._get_owned_work(
            owner_id,
            agent_id,
        )

        await self.session.delete(work)
        await self.session.flush()