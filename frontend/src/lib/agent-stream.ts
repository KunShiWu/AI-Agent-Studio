import type {
    AgentRunRequest,
    AgentRunResponse,
    AgentStreamEvent,
} from "@/lib/agent-types";

export async function streamAgent(
    request: AgentRunRequest,
    onEvent: (event: AgentStreamEvent) => void,
    signal?: AbortSignal
): Promise<AgentRunResponse> {
    const response = await fetch("/api/agent/stream", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            Accept: "text/event-stream",
        },
        body: JSON.stringify(request),
        signal,
    });

    if (!response.ok) {
        throw new Error("智能体运行请求失败");
    }

    if (
        !response.body ||
        !response.headers
            .get("content-type")
            ?.includes("text/event-stream")
    ) {
        throw new Error("未获取到有效流式响应");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");

    let buffer = "";

    try {
        while (true) {
            const { done, value } = await reader.read();

            buffer += done
                ? decoder.decode()
                : decoder.decode(value, { stream: true });

            let boundary: RegExpExecArray | null;

            while (
                (boundary = /\r?\n\r?\n/.exec(buffer)) !== null
            ) {
                const block = buffer.slice(0, boundary.index);

                buffer = buffer.slice(
                    boundary.index + boundary[0].length
                );

                let eventType = "message";
                const dataLines: string[] = [];

                for (const line of block.split(/\r?\n/)) {
                    if (line.startsWith("event:")) {
                        eventType = line.slice(6).trim();
                    }

                    if (line.startsWith("data:")) {
                        dataLines.push(
                            line.slice(5).replace(/^ /, "")
                        );
                    }
                }

                if (dataLines.length === 0) {
                    continue;
                }

                const event = {
                    type: eventType,
                    data: JSON.parse(dataLines.join("\n")),
                } as AgentStreamEvent;

                if (event.type === "error") {
                    throw new Error(event.data.message);
                }

                if (event.type === "done") {
                    onEvent(event);
                    return event.data;
                }

                onEvent(event);
            }

            if (done) {
                break;
            }
        }

        throw new Error("智能体连接提前结束");
    } finally {
        await reader.cancel().catch(() => { });
        reader.releaseLock();
    }
}