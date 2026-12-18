import re
from pathlib import Path

import yaml

from app.mcp_client.catalog import ALLOWED_TOOL_NAMES
from app.schemas.skill import SkillInfo


class SkillLoadError(ValueError):
    """技能加载或解析失败。"""


def parse_frontmatter(
    content: str,
) -> tuple[dict, str]:
    """解析SKILL.md中的YAML元数据和Markdown正文。"""

    lines = content.splitlines()

    if not lines or lines[0] != "---":
        raise ValueError("缺少YAML起始标记")

    try:
        end_index = lines.index("---", 1)

    except ValueError:
        raise ValueError(
            "缺少YAML结束标记"
        ) from None

    yaml_content = "\n".join(
        lines[1:end_index]
    )

    metadata = yaml.safe_load(yaml_content)

    if not isinstance(metadata, dict):
        raise ValueError("YAML元数据格式错误")

    body = "\n".join(
        lines[end_index + 1:]
    ).strip()

    return metadata, body


def parse_skill_body(
    body: str,
) -> tuple[list[str], str]:
    """提取技能执行步骤和注意事项。"""

    lines = [
        line.strip()
        for line in body.splitlines()
    ]

    # 1. 定位两个固定小节
    try:
        steps_index = lines.index("## 执行步骤")
        notes_index = lines.index("## 注意事项")

    except ValueError:
        raise ValueError(
            "缺少执行步骤或注意事项小节"
        ) from None

    if steps_index >= notes_index:
        raise ValueError("技能小节顺序错误")

    # 2. 提取执行步骤
    steps = []

    for line in lines[
        steps_index + 1:notes_index
    ]:

        if not line:
            continue

        match = re.fullmatch(
            r"(\d+)\.\s+(.+)",
            line,
        )

        if not match:
            raise ValueError(
                f"执行步骤格式错误：{line}"
            )

        number = int(match.group(1))
        step = match.group(2).strip()

        if number != len(steps) + 1:
            raise ValueError("执行步骤编号不连续")

        steps.append(step)

    # 3. 提取注意事项
    notes = "\n".join(
        lines[notes_index + 1:]
    ).strip()

    if not steps:
        raise ValueError("技能执行步骤不能为空")

    return steps, notes


def load_skill(path: Path) -> SkillInfo:
    """加载单个SKILL.md文件。"""

    try:

        # 1. 读取技能文件
        content = path.read_text(
            encoding="utf-8-sig"
        )

        # 2. 解析YAML元数据
        metadata, body = parse_frontmatter(
            content
        )

        name = metadata.get("name")
        description = metadata.get("description")

        if name != path.parent.name:
            raise ValueError(
                "技能名称与目录名称不一致"
            )

        if (
            not isinstance(description, str)
            or not description.strip()
        ):
            raise ValueError("技能描述不能为空")

        extra = metadata.get("metadata")

        if not isinstance(extra, dict):
            raise ValueError("缺少技能展示元数据")

        required_fields = [
            "display_name",
            "category",
            "icon",
            "version",
            "recommended_tools",
        ]

        for field in required_fields:

            value = extra.get(field)

            if not isinstance(value, str):
                raise ValueError(
                    f"元数据字段类型错误：{field}"
                )

            if (
                field != "recommended_tools"
                and not value.strip()
            ):
                raise ValueError(
                    f"元数据字段不能为空：{field}"
                )

        # 3. 解析推荐工具
        recommended_tools = list(
            dict.fromkeys(
                tool.strip()
                for tool in extra[
                    "recommended_tools"
                ].split(",")
                if tool.strip()
            )
        )

        unknown_tools = (
            set(recommended_tools)
            - ALLOWED_TOOL_NAMES
        )

        if unknown_tools:
            raise ValueError(
                "包含未知推荐工具："
                + ", ".join(sorted(unknown_tools))
            )

        # 4. 解析Markdown正文
        steps, notes = parse_skill_body(body)

        # 5. 转换为统一Skill对象
        return SkillInfo(
            name=name,
            display_name=extra["display_name"],
            description=description,
            category=extra["category"],
            icon=extra["icon"],
            version=extra["version"],
            recommended_tools=recommended_tools,
            steps=steps,
            notes=notes,
        )

    except (
        OSError,
        UnicodeError,
        ValueError,
        yaml.YAMLError,
    ) as exc:

        raise SkillLoadError(
            f"技能 {path.parent.name} 加载失败：{exc}"
        ) from exc