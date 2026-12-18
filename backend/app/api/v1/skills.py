import logging

from fastapi import APIRouter, HTTPException
from fastapi import Depends

from app.dependencies.auth import (
    require_authenticated_request,
)
from app.schemas.skill import (
    SkillId,
    SkillInfo,
    SkillListResponse,
)

from app.skills.loader import SkillLoadError

from app.skills.manager import (
    list_skills,
    get_skill,
    SkillNotFoundError,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1",
    tags=["技能"],
    dependencies=[
    Depends(require_authenticated_request)
],
)


@router.get(
    "/skills",
    response_model=SkillListResponse,
)
def get_skill_list():
    """获取全部公共技能。"""

    try:

        skills = list_skills()

        return SkillListResponse(
            count=len(skills),
            skills=skills,
        )

    except SkillLoadError as exc:

        logger.error(
            "技能库加载失败：%s",
            exc,
        )

        raise HTTPException(
            status_code=503,
            detail="技能库暂时不可用。",
        ) from exc


@router.get(
    "/skills/{skill_id}",
    response_model=SkillInfo,
)
def get_skill_detail(skill_id: SkillId):
    """获取指定技能的详细信息。"""

    try:

        return get_skill(skill_id)

    except SkillNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail="指定技能不存在。",
        ) from exc

    except SkillLoadError as exc:

        logger.error(
            "技能加载失败：%s",
            exc,
        )

        raise HTTPException(
            status_code=503,
            detail="技能暂时不可用。",
        ) from exc