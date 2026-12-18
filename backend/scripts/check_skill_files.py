import re
from pathlib import Path

import yaml

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SKILL_LIBRARY = PROJECT_ROOT / "skill-library"


def check_skill_file(path: Path):
    """检查公共Skill文件格式。"""

    lines = path.read_text(
        encoding="utf-8-sig"
    ).splitlines()

    # 1. 检查YAML元数据边界
    if not lines or lines[0].strip() != "---":
        raise ValueError("缺少YAML元数据起始标记")

    try:
        end_index = lines.index("---", 1)
    except ValueError:
        raise ValueError("缺少YAML元数据结束标记")

    # 2. 解析YAML元数据
    metadata = yaml.safe_load(
        "\n".join(lines[1:end_index])
    )

    if not isinstance(metadata, dict):
        raise ValueError("YAML元数据格式错误")

    name = metadata.get("name")
    description = metadata.get("description")

    # 3. 检查技能名称
    if (
        not isinstance(name, str)
        or len(name) > 64
        or not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*",
            name,
        )
    ):
        raise ValueError("技能名称格式错误")

    if name != path.parent.name:
        raise ValueError("技能名称必须与目录名称一致")

    # 4. 检查技能描述
    if (
        not isinstance(description, str)
        or not description.strip()
        or len(description) > 1024
    ):
        raise ValueError("技能描述格式错误")

    # 5. 检查教学展示信息
    extra = metadata.get("metadata")

    if not isinstance(extra, dict):
        raise ValueError("缺少教学展示元数据")

    required_fields = [
        "display_name",
        "category",
        "icon",
        "version",
        "recommended_tools",
    ]

    for field in required_fields:
        if not isinstance(extra.get(field), str):
            raise ValueError(
                f"缺少或无效的元数据字段：{field}"
            )

    # 6. 检查推荐工具是否已经存在
    recommended_tools = [
        name.strip()
        for name in extra["recommended_tools"].split(",")
        if name.strip()
    ]

    unknown_tools = (
        set(recommended_tools) - ALLOWED_TOOL_NAMES
    )

    if unknown_tools:
        raise ValueError(
            f"包含未知推荐工具：{unknown_tools}"
        )

    # 7. 检查Markdown正文
    body = "\n".join(lines[end_index + 1:])

    if "## 执行步骤" not in body:
        raise ValueError("缺少执行步骤小节")

    if "## 注意事项" not in body:
        raise ValueError("缺少注意事项小节")

    print(
        f"[PASS] {name} "
        f"({extra['display_name']})"
    )

    print("推荐工具：", recommended_tools)


def main():

    print("正在检查Skill技能库...")

    paths = sorted(
        SKILL_LIBRARY.glob("*/SKILL.md")
    )

    if not paths:
        raise RuntimeError("未找到SKILL.md文件")

    failed = 0

    for path in paths:

        try:
            check_skill_file(path)

        except Exception as exc:
            failed += 1
            print(
                f"[FAIL] {path.parent.name}：{exc}"
            )

    print("\n技能文件数量：", len(paths))
    print("检查通过数量：", len(paths) - failed)
    print("检查失败数量：", failed)

    if failed:
        raise SystemExit(1)

    print("\n所有Skill文件检查通过！")


if __name__ == "__main__":
    main()