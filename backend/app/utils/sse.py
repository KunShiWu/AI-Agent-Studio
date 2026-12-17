
import json
from typing import Any


def format_sse(
    event: str,
    data: dict[str, Any],
) -> str:
    """将事件数据转换为标准 SSE 格式。"""

    json_data = json.dumps(
        data,
        ensure_ascii=False,
    )

    return f"event: {event}\ndata: {json_data}\n\n"
