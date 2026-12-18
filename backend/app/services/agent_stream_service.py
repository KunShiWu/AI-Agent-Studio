
import asyncio
import logging

from collections.abc import AsyncIterator
from contextlib import aclosing

from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    ToolMessage,
)

from app.agent.memory import build_agent_messages

from app.agent.factory import (
    build_agent,
    ForbiddenToolError,
)

from app.core.config import settings

from app.schemas.agent import (
    AgentRunRequest,
    AgentRunResponse,
)

from app.services.agent_service import extract_tool_records
from app.services.chat_service import extract_text

from app.utils.sse import format_sse
from app.skills.resolver import InvalidSkillSelectionError
from app.skills.loader import SkillLoadError

logger = logging.getLogger(__name__)

AGENT_TIMEOUT = 90


async def stream_configured_agent(
    request: AgentRunRequest,
) -> AsyncIterator[str]:
    """根据配置运行Agent并持续返回SSE事件。"""

    try:
        async with asyncio.timeout(AGENT_TIMEOUT):

            # 1. 使用Agent Factory创建智能体
            instance = await build_agent(
                request.config
            )

            enabled_tools = instance.enabled_tools

            # 2. 发送开始事件
            yield format_sse(
                "start",
                {
                    "agent_name": instance.config.name,
                    "model": settings.llm_model,
                    "enabled_tools": enabled_tools,
                    "history_turns": len(request.history),
                },
            )
            # 发送实际加载的技能信息
            for skill in instance.loaded_skills:

                yield format_sse(
                    "skill_loaded",
                    skill.model_dump(mode="json"),
                )
            # 3. 初始化运行状态
            final_messages = []

            pending_calls = {}

            finished_calls = set()

            has_partial_text = False

            # 4. 创建Agent流式执行器
# 4. 构建当前任务的问答上下文
            agent_messages = build_agent_messages(
                request.message,
                request.history,
            )

            yield format_sse(
                "context_ready",
                {
                    "history_turns": (len(agent_messages) - 1) // 2,
                    "message_count": len(agent_messages),
                },
            )

            model_round = 0

            # 创建Agent流式执行器
            events = instance.agent.astream(
                {"messages": agent_messages},
                config={
                    "recursion_limit": 20,
                },
                stream_mode=[
                    "messages",
                    "updates",
                    "values",
                ],
            )
            async with aclosing(events) as stream:

                async for mode, data in stream:

                    # ==========================
                    # 模型文本流式输出
                    # ==========================
                    if mode == "messages":

                        chunk, metadata = data

                        if not isinstance(
                            chunk,
                            AIMessageChunk,
                        ):
                            continue

                        if metadata.get(
                            "langgraph_node"
                        ) != "model":
                            continue

                        text = extract_text(
                            chunk.content
                        )

                        if text:
                            has_partial_text = True

                            yield format_sse(
                                "delta",
                                {
                                    "content": text,
                                },
                            )

                    # ==========================
                    # Agent节点状态更新
                    # ==========================
                    elif mode == "updates":

                        for node_name, update in data.items():

                            if not isinstance(update, dict):
                                continue

                            messages = update.get(
                                "messages",
                                [],
                            )

                            if not isinstance(messages, list):
                                messages = [messages]

                            for message in messages:

                                # 模型生成工具调用请求
                                if isinstance(message, AIMessage):
                                    if node_name == "model":
                                        model_round += 1

                                        yield format_sse(
                                            "model_step",
                                            {
                                                "round": model_round,
                                                "tool_calls": len(message.tool_calls),
                                                "invalid_tool_calls": len(
                                                    message.invalid_tool_calls
                                                ),
                                            },
                                        )    
                                    if message.tool_calls and has_partial_text:

                                        yield format_sse(
                                            "answer_reset",
                                            {},
                                        )

                                        has_partial_text = False

                                    for call in message.tool_calls:

                                        call_id = call.get("id")

                                        if not call_id:
                                            continue

                                        if call_id in pending_calls:
                                            continue

                                        pending_calls[call_id] = call

                                        yield format_sse(
                                            "tool_start",
                                            {
                                                "call_id": call_id,
                                                "name": call["name"],
                                                "arguments": call["args"],
                                            },
                                        )

                                # 工具返回执行结果
                                elif isinstance(message, ToolMessage):

                                    call_id = message.tool_call_id

                                    if call_id in finished_calls:
                                        continue

                                    call = pending_calls.get(call_id)

                                    if call is None:
                                        continue

                                    finished_calls.add(call_id)

                                    tool_name = call["name"]

                                    success = (
                                        message.status == "success"
                                        and tool_name in enabled_tools
                                        and message.name == tool_name
                                    )

                                    if success:

                                        if tool_name == "get_plant_quiz":
                                            result = "已获取植物问答题目"
                                        else:
                                            result = extract_text(
                                                message.content
                                            )

                                        yield format_sse(
                                            "tool_end",
                                            {
                                                "call_id": call_id,
                                                "name": tool_name,
                                                "result": result,
                                                "status": "success",
                                            },
                                        )

                                    else:

                                        yield format_sse(
                                            "tool_error",
                                            {
                                                "call_id": call_id,
                                                "name": tool_name,
                                                "result": "工具执行失败或未获授权",
                                                "status": "error",
                                            },
                                        )

                    # ==========================
                    # 保存Agent完整状态
                    # ==========================
                    elif mode == "values":

                        final_messages = data.get(
                            "messages",
                            [],
                        )

            # 5. 校验最终模型回答
            if (
                not final_messages
                or not isinstance(
                    final_messages[-1],
                    AIMessage,
                )
                or final_messages[-1].tool_calls
                or final_messages[-1].invalid_tool_calls
            ):
                raise RuntimeError(
                    "Agent未返回有效的最终回答"
                )

            answer = extract_text(
                final_messages[-1].content
            )

            if not answer.strip():
                raise RuntimeError("Agent返回空回答")

            # 6. 提取完整工具调用记录
            tool_records = extract_tool_records(
                final_messages,
                enabled_tools,
            )

            # 7. 构建最终响应
            response = AgentRunResponse(
                agent_name=instance.config.name,
                model=settings.llm_model,
                answer=answer,
                enabled_tools=enabled_tools,
                tool_calls=tool_records,
                loaded_skills=instance.loaded_skills,
            )

            # 8. 发送完成事件
            yield format_sse(
                "done",
                response.model_dump(mode="json"),
            )
    except InvalidSkillSelectionError as exc:
        yield format_sse(
            "error",
            {
                "code": "INVALID_SKILL",
                "message": str(exc),
            },
        )
    
    except SkillLoadError:

        yield format_sse(
            "error",
            {
                "code": "SKILL_UNAVAILABLE",
                "message": "技能加载失败，请稍后重试。",
            },
        )
    except ForbiddenToolError:

        yield format_sse(
            "error",
            {
                "code": "FORBIDDEN_TOOL",
                "message": "包含未授权的工具。",
            },
        )

    except TimeoutError:

        yield format_sse(
            "error",
            {
                "code": "TIMEOUT",
                "message": "智能体运行超时，请重新尝试。",
            },
        )

    except asyncio.CancelledError:

        logger.info("客户端已取消Agent流式请求")

        raise

    except Exception as exc:

        logger.error(
            "Agent流式运行失败，异常类型：%s",
            type(exc).__name__,
        )

        yield format_sse(
            "error",
            {
                "code": "AGENT_ERROR",
                "message": "智能体服务暂时不可用，请稍后重试。",
            },
        )
