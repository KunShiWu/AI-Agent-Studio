
import ast
import math
import operator


# 安全限制
MAX_EXPRESSION_LENGTH = 200
MAX_AST_NODES = 80
MAX_ABS_VALUE = 10 ** 12
MAX_EXPONENT = 12


# 允许执行的二元运算符
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


# 允许执行的一元运算符
UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def validate_number(value: int | float) -> int | float:
    """检查数值类型及大小是否符合要求。"""

    if type(value) not in (int, float):
        raise ValueError("仅支持整数和实数运算")

    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("计算结果不是有效数值")

    if abs(value) > MAX_ABS_VALUE:
        raise ValueError("数值超出允许的计算范围")

    return value


def evaluate_node(node: ast.AST) -> int | float:
    """递归计算允许执行的 AST 节点。"""

    # 数字常量
    if isinstance(node, ast.Constant):
        return validate_number(node.value)

    # 二元运算，例如 1 + 2
    if isinstance(node, ast.BinOp):

        operation = BINARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("不支持该运算符")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        # 限制乘方运算的指数
        if isinstance(node.op, ast.Pow):
            if abs(right) > MAX_EXPONENT:
                raise ValueError("乘方指数超出允许范围")

        result = operation(left, right)

        return validate_number(result)

    # 一元运算，例如 -5 或 +5
    if isinstance(node, ast.UnaryOp):

        operation = UNARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("不支持该一元运算符")

        result = operation(
            evaluate_node(node.operand)
        )

        return validate_number(result)

    # 拒绝函数调用、变量、属性访问等其他语法
    raise ValueError("表达式包含不支持的内容")


def calculate(expression: str) -> dict[str, str | int | float]:
    """
    计算数学表达式并返回计算结果。

    支持加法、减法、乘法、除法、整除、取余、
    乘方、括号、小数和负数运算。

    Args:
        expression: 数学表达式，例如 (25 + 36) * 2。
                    乘方使用 **，乘法使用 * 或 ×，
                    除法使用 / 或 ÷。
    """

    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ValueError("数学表达式过长")

    expression = expression.strip()

    if not expression:
        raise ValueError("数学表达式不能为空")

    # 兼容学生常用的数学符号
    expression = (
        expression
        .replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("（", "(")
        .replace("）", ")")
    )

    try:
        tree = ast.parse(
            expression,
            mode="eval",
        )

    except SyntaxError:
        raise ValueError("数学表达式格式错误") from None

    # 限制表达式复杂度
    if sum(1 for _ in ast.walk(tree)) > MAX_AST_NODES:
        raise ValueError("数学表达式过于复杂")

    try:
        result = evaluate_node(tree.body)

    except ZeroDivisionError:
        raise ValueError("除数不能为零") from None

    except OverflowError:
        raise ValueError("计算结果超出允许范围") from None

    # 将 12.0 等整数形式统一转换为整数
    if isinstance(result, float) and result.is_integer():
        result = int(result)

    return {
        "expression": expression,
        "result": result,
    }
