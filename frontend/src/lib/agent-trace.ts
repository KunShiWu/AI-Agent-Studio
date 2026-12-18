import type { AgentStreamEvent } from "@/lib/agent-types";

export interface RunTraceItem {
    title: string;
    detail?: string;
    tone: "info" | "success" | "error" | "stopped";
}

export function eventToTrace(
    event: AgentStreamEvent
): RunTraceItem | null {

    switch (event.type) {

        case "start":
            return {
                title: "智能体配置已加载",
                detail: `${event.data.agent_name} · Prompt 已组装 · 已装配 ${event.data.enabled_tools.length} 个工具`,
                tone: "success",
            };

        case "skill_loaded":
            return {
                title: `加载技能：${event.data.display_name}`,
                detail: `已加载 ${event.data.steps.length} 个指导步骤`,
                tone: "success",
            };

        case "context_ready":
            return {
                title: "问答上下文已准备",
                detail: `携带 ${event.data.history_turns} 轮历史，共 ${event.data.message_count} 条问答消息（含当前问题）`,
                tone: "success",
            };

        case "model_step":
            return {
                title: `第 ${event.data.round} 轮模型响应`,
                detail:
                    event.data.tool_calls > 0
                        ? `返回 ${event.data.tool_calls} 个工具请求` +
                        (event.data.invalid_tool_calls > 0
                            ? `，另有 ${event.data.invalid_tool_calls} 个无效请求`
                            : "")
                        : event.data.invalid_tool_calls > 0
                            ? `存在 ${event.data.invalid_tool_calls} 个无效工具请求`
                            : "本轮没有请求工具",
                tone:
                    event.data.invalid_tool_calls > 0
                        ? "error"
                        : "info",
            };

        case "tool_start":
            return {
                title: `请求调用工具：${event.data.name}`,
                detail: "等待工具执行结果",
                tone: "info",
            };

        case "tool_end":
            return {
                title: `工具返回成功：${event.data.name}`,
                tone: "success",
            };

        case "tool_error":
            return {
                title: `工具执行失败：${event.data.name}`,
                detail: "本次工具调用未成功",
                tone: "error",
            };

        case "done":
            return {
                title: "智能体运行完成",
                detail: "已收到最终回答",
                tone: "success",
            };

        default:
            return null;
    }
}