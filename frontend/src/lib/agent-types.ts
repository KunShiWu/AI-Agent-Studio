export interface ToolInfo {
    name: string;
    display_name: string;
    description: string;
    summary: string;
    category: string;
    icon: string;
    input_schema: Record<string, unknown>;
}

export interface ToolListResponse {
    count: number;
    tools: ToolInfo[];
}

export interface AgentConfig {
    name: string;
    role: string;
    system_prompt: string;
    tool_names: string[];
}

export interface AgentRunRequest {
    config: AgentConfig;
    message: string;
}

export interface ToolCallRecord {
    call_id: string;
    name: string;
    arguments: Record<string, unknown>;
    result: string | null;
    status:
    | "pending"
    | "success"
    | "error"
    | "not_executed";
}

export interface AgentRunResponse {
    agent_name: string;
    model: string;
    answer: string;
    enabled_tools: string[];
    tool_calls: ToolCallRecord[];
}

export type AgentStreamEvent =
    | {
        type: "start";
        data: {
            agent_name: string;
            model: string;
            enabled_tools: string[];
        };
    }
    | {
        type: "delta";
        data: { content: string };
    }
    | {
        type: "answer_reset";
        data: Record<string, never>;
    }
    | {
        type: "tool_start";
        data: {
            call_id: string;
            name: string;
            arguments: Record<string, unknown>;
        };
    }
    | {
        type: "tool_end" | "tool_error";
        data: {
            call_id: string;
            name: string;
            result: string;
            status: "success" | "error";
        };
    }
    | {
        type: "done";
        data: AgentRunResponse;
    }
    | {
        type: "error";
        data: {
            code: string;
            message: string;
        };
    };