
interface StreamHandlers {
    onStart: (model: string) => void;
    onDelta: (content: string) => void;
    onDone: () => void;
}

export async function streamChat(
    message: string,
    handlers: StreamHandlers,
    signal?: AbortSignal
): Promise<void> {
    const response = await fetch("/api/chat/stream", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            Accept: "text/event-stream",
        },
        body: JSON.stringify({ message }),
        signal,
    });

    if (!response.ok) {
        throw new Error("聊天请求失败，请稍后重试");
    }

    if (!response.body) {
        throw new Error("未获取到流式响应");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");

    let buffer = "";

    try {
        while (true) {
            const { done, value } = await reader.read();

            if (done) {
                buffer += decoder.decode();
            } else {
                buffer += decoder.decode(value, {
                    stream: true,
                });
            }

            let boundary: RegExpExecArray | null;

            while (
                (boundary = /\r?\n\r?\n/.exec(buffer)) !== null
            ) {
                const eventBlock = buffer.slice(
                    0,
                    boundary.index
                );

                buffer = buffer.slice(
                    boundary.index + boundary[0].length
                );

                let eventType = "message";
                const dataLines: string[] = [];

                for (const line of eventBlock.split(/\r?\n/)) {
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

                const data = JSON.parse(dataLines.join("\n"));

                switch (eventType) {
                    case "start":
                        handlers.onStart(data.model);
                        break;

                    case "delta":
                        if (typeof data.content === "string") {
                            handlers.onDelta(data.content);
                        }
                        break;

                    case "done":
                        handlers.onDone();
                        return;

                    case "error":
                        throw new Error(
                            data.message || "AI服务发生异常"
                        );
                }
            }

            if (done) {
                break;
            }
        }

        throw new Error("流式连接提前结束，请重新尝试");
    } finally {
        await reader.cancel().catch(() => { });
        reader.releaseLock();
    }
}
