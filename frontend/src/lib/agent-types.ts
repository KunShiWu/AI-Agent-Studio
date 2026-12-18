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
    skills: SkillSelection[];
}

export interface AgentHistoryTurn {

    question: string;

    answer: string;

}


export interface AgentRunRequest {

    config: AgentConfig;

    message: string;

    history?: AgentHistoryTurn[];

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
    loaded_skills: LoadedSkill[];
}

export type AgentStreamEvent =
    | {
        type: "start";
        data: {
            agent_name: string;
            model: string;
            enabled_tools: string[];
            history_turns?: number;
        };
    }
    | {
        type: "context_ready";
        data: {
            history_turns: number;
            message_count: number;
        };
    }
    | {
        type: "model_step";
        data: {
            round: number;
            tool_calls: number;
            invalid_tool_calls: number;
        };
    }
    | {
        type: "skill_loaded";
        data: LoadedSkill;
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

export interface SkillInfo {
    name: string;
    display_name: string;
    description: string;
    category: string;
    icon: string;
    version: string;
    recommended_tools: string[];
    steps: string[];
    notes: string;
}

export interface SkillListResponse {
    count: number;
    skills: SkillInfo[];
}

export interface SkillSelection {
    skill_id: string;
    custom_steps: string[] | null;
}

export interface LoadedSkill {
    skill_id: string;
    display_name: string;
    description: string;
    version: string;
    steps: string[];
    notes: string;
    recommended_tools: string[];
    missing_tools: string[];
    customized: boolean;
}

export type CreationMode = "basic" | "advanced";

export interface AgentPreviewResponse {
    agent_name: string;
    prompt_preview: string;
    enabled_tools: string[];
    loaded_skills: LoadedSkill[];
}

export interface AgentWorkSaveRequest {

    config: AgentConfig;

    creation_mode: CreationMode;

}


export interface AgentWorkResponse {

    id: string;

    config: AgentConfig;

    creation_mode: CreationMode;

    created_at: string;

    updated_at: string;

}