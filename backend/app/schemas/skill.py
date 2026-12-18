from typing import Annotated

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    StringConstraints,
)


SkillId = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=64,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    ),
]


SkillStep = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=500,
    ),
]


class SkillInfo(BaseModel):
    """公共技能详细信息。"""

    model_config = ConfigDict(
        extra="forbid",
    )

    name: SkillId

    display_name: str

    description: str = Field(
        min_length=1,
        max_length=1024,
    )

    category: str

    icon: str

    version: str

    recommended_tools: list[str] = Field(
        default_factory=list,
    )

    steps: list[SkillStep] = Field(
        min_length=1,
        max_length=12,
    )

    notes: str = Field(
        default="",
        max_length=4000,
    )


class SkillListResponse(BaseModel):
    """公共技能列表响应。"""

    count: int

    skills: list[SkillInfo]


class SkillSelection(BaseModel):
    """学生选择的技能及自定义步骤。"""

    model_config = ConfigDict(
        extra="forbid",
    )

    skill_id: SkillId

    custom_steps: list[SkillStep] | None = Field(
        default=None,
        min_length=1,
        max_length=12,
    )

class LoadedSkill(BaseModel):
    """智能体运行时实际加载的技能。"""

    skill_id: SkillId

    display_name: str

    description: str

    version: str

    steps: list[SkillStep]

    notes: str

    recommended_tools: list[str]

    missing_tools: list[str] = Field(
        default_factory=list,
    )

    customized: bool = False