import type {
    AgentConfig,
    AgentWorkResponse,
    AgentWorkSaveRequest,
    SkillSelection,
} from "@/lib/agent-types";

export const MAX_IMPORT_BYTES = 512 * 1024;


// 1. 定义智能体文件格式

interface AgentFile extends AgentWorkSaveRequest {
    format: "ai-agent-studio";
    version: 1;
}


// 2. 基础数据校验

function isRecord(
    value: unknown
): value is Record<string, unknown> {
    return (
        typeof value === "object" &&
        value !== null &&
        !Array.isArray(value)
    );
}

function hasExactKeys(
    value: Record<string, unknown>,
    keys: string[]
): boolean {
    return (
        Object.keys(value).length === keys.length &&
        keys.every((key) => Object.hasOwn(value, key))
    );
}

function readText(
    value: unknown,
    label: string,
    min: number,
    max: number
): string {

    if (typeof value !== "string") {
        throw new Error(`${label}必须是文本`);
    }

    const text = value.trim();
    const length = Array.from(text).length;

    if (length < min || length > max) {
        throw new Error(
            `${label}的长度必须为 ${min}～${max} 个字符`
        );
    }

    return text;
}


// 3. 校验 Skill 配置

function parseSkills(value: unknown): SkillSelection[] {

    if (!Array.isArray(value) || value.length > 8) {
        throw new Error("技能必须是数组，最多选择 8 个");
    }

    const skills = value.map((item): SkillSelection => {

        if (
            !isRecord(item) ||
            !hasExactKeys(item, ["skill_id", "custom_steps"])
        ) {
            throw new Error("技能配置格式不正确");
        }

        const skillId = readText(
            item.skill_id,
            "技能 ID",
            1,
            64
        );

        if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(skillId)) {
            throw new Error("技能 ID 格式不正确");
        }

        if (item.custom_steps === null) {
            return {
                skill_id: skillId,
                custom_steps: null,
            };
        }

        if (
            !Array.isArray(item.custom_steps) ||
            item.custom_steps.length < 1 ||
            item.custom_steps.length > 12
        ) {
            throw new Error("自定义技能必须有 1～12 个步骤");
        }

        return {
            skill_id: skillId,
            custom_steps: item.custom_steps.map((step) =>
                readText(step, "技能步骤", 1, 500)
            ),
        };

    });

    if (
        new Set(skills.map((skill) => skill.skill_id)).size
        !== skills.length
    ) {
        throw new Error("不能重复选择同一个技能");
    }

    return skills;
}


// 4. 解析导入文件

export function parseAgentFile(
    text: string
): AgentWorkSaveRequest {

    let raw: unknown;

    try {
        raw = JSON.parse(text.replace(/^\uFEFF/, ""));
    } catch {
        throw new Error("文件不是有效的 JSON");
    }

    if (
        !isRecord(raw) ||
        raw.format !== "ai-agent-studio" ||
        raw.version !== 1 ||
        !hasExactKeys(raw, [
            "format",
            "version",
            "config",
            "creation_mode",
        ])
    ) {
        throw new Error("不支持的智能体文件格式或版本");
    }

    if (
        raw.creation_mode !== "basic" &&
        raw.creation_mode !== "advanced"
    ) {
        throw new Error("创作模式不正确");
    }

    const config = raw.config;

    if (
        !isRecord(config) ||
        !hasExactKeys(config, [
            "name",
            "role",
            "system_prompt",
            "tool_names",
            "skills",
        ])
    ) {
        throw new Error("智能体配置格式不正确");
    }

    if (
        !Array.isArray(config.tool_names) ||
        config.tool_names.length > 20
    ) {
        throw new Error("工具必须是数组，最多选择 20 个");
    }

    const toolNames = config.tool_names.map((name) =>
        readText(name, "工具名称", 1, 128)
    );

    return {
        creation_mode: raw.creation_mode,
        config: {
            name: readText(
                config.name, "智能体名称", 1, 50
            ),

            role: readText(
                config.role, "角色设定", 1, 200
            ),

            system_prompt: readText(
                config.system_prompt, "Prompt", 0, 6000
            ),

            tool_names: [...new Set(toolNames)],

            skills: parseSkills(config.skills),
        },
    };
}


// 5. 构建导出数据

export function buildAgentFile(
    work: AgentWorkResponse
): AgentFile {

    const config: AgentConfig = {
        name: work.config.name,
        role: work.config.role,
        system_prompt: work.config.system_prompt,
        tool_names: [...work.config.tool_names],

        skills: work.config.skills.map((skill) => ({
            skill_id: skill.skill_id,

            custom_steps:
                skill.custom_steps === null
                    ? null
                    : [...skill.custom_steps],
        })),
    };

    return {
        format: "ai-agent-studio",
        version: 1,
        creation_mode: work.creation_mode,
        config,
    };
}


// 6. 下载 JSON 文件

export function downloadAgentFile(
    work: AgentWorkResponse
) {

    const file = buildAgentFile(work);

    const blob = new Blob(
        [JSON.stringify(file, null, 2)],
        {
            type: "application/json;charset=utf-8",
        }
    );

    const safeName = Array.from(work.config.name)
        .filter((char) => char.charCodeAt(0) >= 32)
        .join("")
        .replace(/[<>:"/\\|?*]/g, "_")
        .replace(/\s+/g, "_")
        .slice(0, 50);

    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");

    anchor.href = url;
    anchor.download =
        `agent-${safeName || "unnamed"}.json`;

    document.body.appendChild(anchor);

    try {
        anchor.click();
    } finally {
        anchor.remove();

        window.setTimeout(
            () => URL.revokeObjectURL(url),
            1000
        );
    }
}