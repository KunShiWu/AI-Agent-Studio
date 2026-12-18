
from typing import Any

from langchain_core.messages import (
    AIMessage,
    ToolMessage,
)

from app.agent.factory import build_agent
from app.agent.runtime import run_agent

from app.core.config import settings

from app.schemas.agent import (
    AgentRunRequest,
    AgentRunResponse,
    ToolCallRecord,
)

from app.services.chat_service import extract_text


def extract_tool_records(
    messages,
    enabled_tools: list[str],
) -> list[ToolCallRecord]:
    """提取Agent运行过程中的工具调用记录。"""

    records: dict[str, ToolCallRecord] = {}

    for message in messages:

        # 1. 获取模型发起的工具调用
        if isinstance(message, AIMessage):

            for call in message.tool_calls:

                call_id = call.get("id")

                if not call_id:
                    continue

                records[call_id] = ToolCallRecord(
                    call_id=call_id,
                    name=call["name"],
                    arguments=call["args"],
                )

        # 2. 匹配实际工具执行结果
        elif isinstance(message, ToolMessage):

            call_id = message.tool_call_id

            record = records.get(call_id)

            if record is None:
                continue

            if (
                message.status == "success"
                and record.name in enabled_tools
                and message.name == record.name
            ):
                record.status = "success"

                if record.name == "get_plant_quiz":
                    record.result = "已获取植物问答题目"
                else:
                    record.result = extract_text(
                        message.content
                    )

            else:
                record.status = "error"
                record.result = "工具执行失败或未获授权"

    return list(records.values())


async def run_configured_agent(
    request: AgentRunRequest,
) -> dict[str, Any]:
    """根据配置创建并运行Agent。"""

    # 1. 使用Agent Factory创建智能体
    instance = await build_agent(
        request.config
    )

    # 2. 运行智能体
    result = await run_agent(
        instance.agent,
        request.message,
        request.history,
    )

    # 3. 保留原始执行状态
    return {
        "agent_name": instance.config.name,
        "enabled_tools": instance.enabled_tools,
        "loaded_skills": instance.loaded_skills,
        "messages": result["messages"],
    }


async def execute_agent(
    request: AgentRunRequest,
) -> AgentRunResponse:
    """执行智能体并生成标准API响应。"""

    result = await run_configured_agent(
        request
    )

    messages = result["messages"]

    # 1. 检查最终模型消息
    if (
        not messages
        or not isinstance(messages[-1], AIMessage)
        or messages[-1].tool_calls
        or messages[-1].invalid_tool_calls
    ):
        raise RuntimeError("Agent未返回有效的最终回答")

    # 2. 提取最终回答
    answer = extract_text(
        messages[-1].content
    )

    if not answer.strip():
        raise RuntimeError("Agent返回空回答")

    # 3. 提取工具调用记录
    tool_records = extract_tool_records(
        messages,
        result["enabled_tools"],
    )

    # 4. 封装标准响应
    return AgentRunResponse(
        agent_name=result["agent_name"],
        model=settings.llm_model,
        answer=answer,
        enabled_tools=result["enabled_tools"],
        tool_calls=tool_records,
        loaded_skills=result["loaded_skills"],
    )
