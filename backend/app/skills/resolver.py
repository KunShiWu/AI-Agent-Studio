from app.schemas.skill import (
    SkillSelection,
    LoadedSkill,
)

from app.skills.manager import (
    get_skill,
    SkillNotFoundError,
)


class InvalidSkillSelectionError(ValueError):
    """学生选择了无效或重复的技能。"""


def resolve_skills(
    selections: list[SkillSelection],
    enabled_tools: list[str],
) -> list[LoadedSkill]:
    """根据学生配置加载实际使用的技能。"""

    loaded_skills = []

    selected_ids = set()

    enabled_tool_set = set(enabled_tools)

    for selection in selections:

        skill_id = selection.skill_id

        # 1. 检查是否重复装配
        if skill_id in selected_ids:

            raise InvalidSkillSelectionError(
                f"技能重复装配：{skill_id}"
            )

        selected_ids.add(skill_id)

        # 2. 加载公共技能
        try:

            skill = get_skill(skill_id)

        except SkillNotFoundError as exc:

            raise InvalidSkillSelectionError(
                f"指定技能不存在：{skill_id}"
            ) from exc

        # 3. 决定实际执行步骤
        customized = (
            selection.custom_steps is not None
        )

        steps = (
            selection.custom_steps
            if customized
            else skill.steps
        )

        # 4. 检查缺少的推荐工具
        missing_tools = [
            tool_name
            for tool_name in skill.recommended_tools
            if tool_name not in enabled_tool_set
        ]

        # 5. 生成实际加载的技能对象
        loaded_skill = LoadedSkill(
            skill_id=skill.name,
            display_name=skill.display_name,
            description=skill.description,
            version=skill.version,
            steps=steps,
            notes=skill.notes,
            recommended_tools=skill.recommended_tools,
            missing_tools=missing_tools,
            customized=customized,
        )

        loaded_skills.append(loaded_skill)

    return loaded_skills