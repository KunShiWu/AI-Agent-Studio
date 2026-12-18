from pathlib import Path

from app.core.config import BASE_DIR

from app.schemas.skill import SkillInfo

from app.skills.loader import (
    load_skill,
    SkillLoadError,
)


# BASE_DIR为backend目录
PROJECT_ROOT = BASE_DIR.parent

SKILL_LIBRARY = PROJECT_ROOT / "skill-library"


class SkillNotFoundError(LookupError):
    """指定技能不存在。"""


def discover_skill_files() -> list[Path]:
    """发现公共技能库中的SKILL.md文件。"""

    if not SKILL_LIBRARY.is_dir():
        raise SkillLoadError("公共技能库目录不存在")

    root = SKILL_LIBRARY.resolve()

    paths = sorted(
        SKILL_LIBRARY.glob("*/SKILL.md")
    )

    for path in paths:

        if not path.resolve().is_relative_to(root):
            raise SkillLoadError(
                "技能文件超出公共技能库范围"
            )

    return paths


def list_skills() -> list[SkillInfo]:
    """加载全部公共技能。"""

    paths = discover_skill_files()

    return [
        load_skill(path)
        for path in paths
    ]


def get_skill(skill_id: str) -> SkillInfo:
    """根据技能标识加载指定技能。"""

    for path in discover_skill_files():

        if path.parent.name == skill_id:
            return load_skill(path)

    raise SkillNotFoundError(
        f"技能不存在：{skill_id}"
    )