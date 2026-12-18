from app.skills.manager import (
    discover_skill_files,
    list_skills,
    get_skill,
    SkillNotFoundError,
)

from app.skills.loader import load_skill


def main():

    print("========== 技能发现测试 ==========")

    paths = discover_skill_files()

    assert len(paths) >= 8

    for path in paths:
        print("[PASS]", path.parent.name)

    print("\n========== 技能加载测试 ==========")

    skills = list_skills()

    skill_names = {
        skill.name
        for skill in skills
    }

    expected_skills = {
        "math-solving",
        "plant-exploration",
        "story-writing",
        "knowledge-explain",
        "guided-learning",
        "quiz-learning",
        "plan-making",
        "creative-thinking",
    }

    assert expected_skills.issubset(skill_names)

    for skill in skills:

        print("\n技能名称：", skill.display_name)
        print("技能标识：", skill.name)
        print("技能版本：", skill.version)
        print("推荐工具：", skill.recommended_tools)

        print("技能执行步骤：")

        for index, step in enumerate(
            skill.steps,
            start=1,
        ):
            print(f"  {index}. {step}")

        print("注意事项：")
        print(skill.notes)

        assert skill.steps

        print("[PASS] 技能加载成功")

    print("\n========== 技能详情测试 ==========")

    math_skill = get_skill("math-solving")

    assert math_skill.name == "math-solving"
    assert "calculate" in math_skill.recommended_tools

    print("[PASS] 数学解题技能查询正常")

    plant_skill = get_skill("plant-exploration")

    assert "search_plant" in plant_skill.recommended_tools

    print("[PASS] 植物探索技能查询正常")

    print("\n========== 单文件加载测试 ==========")

    for path in paths:

        skill = load_skill(path)

        assert skill.name == path.parent.name

        print("[PASS]", skill.name)

    print("\n========== 不存在技能测试 ==========")

    try:
        get_skill("not-exist-skill")

    except SkillNotFoundError:
        print("[PASS] 正确处理不存在的技能")

    else:
        raise AssertionError(
            "未正确处理不存在的技能"
        )

    print("\n技能总数：", len(skills))

    print("所有Skill加载测试通过！")


if __name__ == "__main__":
    main()