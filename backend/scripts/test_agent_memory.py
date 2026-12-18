from pydantic import ValidationError

from app.agent.memory import (
    build_agent_messages,
    select_memory_history,
)

from app.schemas.agent import (
    AgentConfig,
    AgentHistoryTurn,
    AgentRunRequest,
)


# 1. 测试滑动窗口
history = [
    AgentHistoryTurn(
        question=f"问题{i}",
        answer=f"回答{i}",
    )
    for i in range(1, 26)
]

selected = select_memory_history(history)

assert len(selected) == 20
assert selected[0].question == "问题6"
assert selected[-1].question == "问题25"
assert len(history) == 25

print("25轮中正确选择了最近20轮，原始记录保持25轮")


# 2. 测试消息构建
messages = build_agent_messages("继续", history)

assert len(messages) == 41
assert messages[-1].content == "继续"

print("已正确构建40条历史消息和1条当前消息")


# 3. 测试字符限制
long_turn = AgentHistoryTurn(
    question="问" * 4000,
    answer="答" * 6000,
)

assert select_memory_history(
    [long_turn, long_turn]
) == [long_turn]

print("总字符预算限制生效")


# 4. 测试后端请求校验
for invalid_history in [
    history,
    [long_turn, long_turn],
]:
    try:
        AgentRunRequest(
            config=AgentConfig(),
            message="继续",
            history=invalid_history,
        )

    except ValidationError:
        print("后端成功拒绝超限历史")

    else:
        raise AssertionError("历史长度限制未生效")


# 5. 测试无历史记录的情况
assert len(build_agent_messages("你好")) == 1

print("短期记忆优化测试通过")