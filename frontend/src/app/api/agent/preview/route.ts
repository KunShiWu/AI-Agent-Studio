const BACKEND_URL =
    process.env.BACKEND_URL || "http://127.0.0.1:8000";

export async function POST(request: Request) {
    try {
        const config = await request.json();

        const response = await fetch(
            `${BACKEND_URL}/api/v1/agent/preview`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(config),
                cache: "no-store",
                signal: AbortSignal.timeout(20000),
            }
        );

        const data = await response.json();

        return Response.json(data, {
            status: response.status,
        });
    } catch {
        return Response.json(
            {
                detail: "无法连接智能体预览服务",
            },
            {
                status: 502,
            }
        );
    }
}