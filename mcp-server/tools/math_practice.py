import random

from decimal import Decimal
from typing import Literal, Any


Unit = Literal[
    "mm", "cm", "m", "km",
    "mg", "g", "kg", "t",
]

Difficulty = Literal[
    "easy", "medium", "hard",
]

Operation = Literal[
    "add",
    "subtract",
    "multiply",
    "divide",
    "mixed",
]


# 长度以毫米为基本单位
# 质量以毫克为基本单位
UNIT_FACTORS = {
    "mm": ("length", 1),
    "cm": ("length", 10),
    "m": ("length", 1000),
    "km": ("length", 1000000),

    "mg": ("mass", 1),
    "g": ("mass", 1000),
    "kg": ("mass", 1000000),
    "t": ("mass", 1000000000),
}


def convert_units(
    value: float,
    from_unit: Unit,
    to_unit: Unit,
) -> dict[str, Any]:
    """
    将长度或质量换算成同类单位。

    Args:
        value: 非负数值，范围0至1000000000。
        from_unit: 原单位，支持mm、cm、m、km、
                   mg、g、kg、t。
        to_unit: 目标单位，必须与原单位属于同一类别。
    """

    if not 0 <= value <= 10 ** 9:
        raise ValueError(
            "数值必须在0至1000000000之间"
        )

    if (
        from_unit not in UNIT_FACTORS
        or to_unit not in UNIT_FACTORS
    ):
        raise ValueError("不支持的单位")

    source_type, source_factor = UNIT_FACTORS[from_unit]

    target_type, target_factor = UNIT_FACTORS[to_unit]

    if source_type != target_type:
        raise ValueError("长度和质量不能相互换算")

    result = (
        Decimal(str(value))
        * source_factor
        / target_factor
    )

    return {
        "value": value,
        "from_unit": from_unit,
        "to_unit": to_unit,
        "result": format(result.normalize(), "f"),
    }


def generate_math_question(
    difficulty: Difficulty = "easy",
    operation: Operation = "mixed",
    count: int = 1,
) -> dict[str, Any]:
    """
    随机生成整数四则运算练习题，仅返回题目，
    不返回答案。学生作答后可使用数学计算器核对。

    Args:
        difficulty: easy简单，medium中等，hard进阶。
        operation: add加法，subtract减法，
                   multiply乘法，divide整除，
                   mixed混合。
        count: 题目数量，范围1至5。
    """

    ranges = {
        "easy": ((1, 20), (1, 9)),
        "medium": ((10, 99), (2, 12)),
        "hard": ((100, 999), (10, 99)),
    }

    operations = [
        "add",
        "subtract",
        "multiply",
        "divide",
    ]

    if difficulty not in ranges:
        raise ValueError("不支持的难度")

    if operation not in [*operations, "mixed"]:
        raise ValueError("不支持的运算类型")

    if not 1 <= count <= 5:
        raise ValueError("题目数量必须在1至5之间")

    number_range, factor_range = ranges[difficulty]

    questions = []

    for index in range(1, count + 1):

        selected = (
            random.choice(operations)
            if operation == "mixed"
            else operation
        )

        if selected in ("add", "subtract"):

            a = random.randint(*number_range)
            b = random.randint(*number_range)

            if selected == "subtract":
                a, b = max(a, b), min(a, b)

            symbol = (
                "+"
                if selected == "add"
                else "-"
            )

        else:

            a = random.randint(*factor_range)
            b = random.randint(*factor_range)

            if selected == "divide":
                a, b = a * b, b

            symbol = (
                "*"
                if selected == "multiply"
                else "/"
            )

        expression = f"{a} {symbol} {b}"

        questions.append({
            "id": index,
            "expression": expression,
            "question": (
                expression
                .replace("*", "×")
                .replace("/", "÷")
                + " = ?"
            ),
        })

    return {
        "difficulty": difficulty,
        "count": count,
        "questions": questions,
    }