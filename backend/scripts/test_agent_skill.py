from app.schemas.agent import AgentConfig
from app.schemas.skill import SkillSelection

from app.skills.manager import get_skill

from app.skills.resolver import (
    resolve_skills,
    InvalidSkillSelectionError,
)

from app.agent.factory import build_system_prompt


def test_default_skill():

    loaded = resolve_skills(
        selections=[
            SkillSelection(
                skill_id="math-solving"
            )
        ],
        enabled_tools=["calculate"],
    )

    original = get_skill("math-solving")

    assert len(loaded) == 1
    assert loaded[0].steps == original.steps
    assert loaded[0].customized is False
    assert loaded[0].missing_tools == []

    print("[PASS] 默认技能步骤加载正常")


def test_custom_skill():

    custom_steps = [
        "阅读题目并分析已知条件",
        "使用计算器验证计算结果",
        "总结解题方法",
    ]

    original = get_skill("math-solving")

    loaded = resolve_skills(
        selections=[
            SkillSelection(
                skill_id="math-solving",
                custom_steps=custom_steps,
            )
        ],
        enabled_tools=["calculate"],
    )

    assert loaded[0].customized is True
    assert loaded[0].steps == custom_steps

    # 验证公共注意事项仍然保留
    assert loaded[0].notes == original.notes

    # 验证没有修改公共技能文件
    assert (
        get_skill("math-solving").steps
        == original.steps
    )

    print("[PASS] 自定义技能步骤加载正常")
    print("[PASS] 公共技能内容未被修改")


def test_missing_tools():

    loaded = resolve_skills(
        selections=[
            SkillSelection(
                skill_id="math-solving"
            )
        ],
        enabled_tools=[],
    )

    assert loaded[0].missing_tools == [
        "calculate"
    ]

    print("[PASS] 缺少推荐工具检测正常")


def test_multiple_skills():

    loaded = resolve_skills(
        selections=[
            SkillSelection(
                skill_id="plant-exploration"
            ),
            SkillSelection(
                skill_id="knowledge-explain"
            ),
        ],
        enabled_tools=["search_plant"],
    )

    assert len(loaded) == 2

    assert [
        skill.skill_id
        for skill in loaded
    ] == [
        "plant-exploration",
        "knowledge-explain",
    ]

    print("[PASS] 多技能组合加载正常")


def test_invalid_skills():

    cases = [
        [
            SkillSelection(
                skill_id="not-exist-skill"
            )
        ],
        [
            SkillSelection(
                skill_id="math-solving"
            ),
            SkillSelection(
                skill_id="math-solving"
            ),
        ],
    ]

    for selections in cases:

        try:

            resolve_skills(
                selections=selections,
                enabled_tools=[],
            )

        except InvalidSkillSelectionError:

            print("[PASS] 已拒绝无效技能配置")

        else:

            raise AssertionError(
                "未能拒绝无效技能"
            )


def test_prompt_building():

    config = AgentConfig(
        name="植物探险家",
        role="儿童植物科普老师",
        system_prompt="使用简单有趣的语言回答。",
        tool_names=["search_plant"],
        skills=[
            SkillSelection(
                skill_id="plant-exploration",
                custom_steps=[
                    "查询植物资料",
                    "讲解植物特征",
                    "提出一个趣味问题",
                ],
            )
        ],
    )

    loaded_skills = resolve_skills(
        config.skills,
        config.tool_names,
    )

    prompt = build_system_prompt(
        config=config,
        enabled_tools=config.tool_names,
        loaded_skills=loaded_skills,
    )

    assert "植物探险家" in prompt
    assert "plant-exploration" in prompt
    assert "查询植物资料" in prompt
    assert "讲解植物特征" in prompt
    assert "提出一个趣味问题" in prompt
    assert "search_plant" in prompt

    print("[PASS] Prompt与Skill组合正常")

    print("\n========== 完整Prompt ==========")
    print(prompt)


def main():

    test_default_skill()
    test_custom_skill()
    test_missing_tools()
    test_multiple_skills()
    test_invalid_skills()
    test_prompt_building()

    assert resolve_skills([], []) == []

    print("\n[PASS] 空技能配置正常")

    print("\n所有Agent Skill测试通过！")


if __name__ == "__main__":
    main()