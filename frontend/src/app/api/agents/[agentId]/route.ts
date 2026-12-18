import {
    BACKEND_URL,
    authorizedHeaders,
    clearSession,
    jsonResponse,
} from "@/lib/server/auth";


type Context = {
    params: Promise<{ agentId: string }>;
};


async function forwardAgentWork(
    request: Request,
    context: Context
) {

    try {

        const isPut = request.method === "PUT";

        const authHeaders = await authorizedHeaders(
            request,
            isPut
                ? { "Content-Type": "application/json" }
                : undefined
        );

        if (authHeaders instanceof Response) {
            return authHeaders;
        }

        const { agentId } = await context.params;

        // 验证 UUID 格式
        if (
            !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(agentId)
        ) {
            return jsonResponse(
                { detail: "智能体 ID 不正确" },
                400
            );
        }

        const response = await fetch(
            `${BACKEND_URL}/api/v1/agents/${agentId}`,
            {
                method: request.method,

                headers: authHeaders,

                body: isPut
                    ? await request.text()
                    : undefined,

                cache: "no-store",

                signal: AbortSignal.timeout(15000),
            }
        );

        if (response.status === 401) {

            return clearSession(
                jsonResponse(
                    { detail: "登录已失效，请重新登录" },
                    401
                )
            );
        }

        // DELETE 成功时，后端返回 204
        if (response.status === 204) {

            return new Response(null, {
                status: 204,
                headers: {
                    "Cache-Control": "no-store",
                },
            });
        }

        const data = await response.json();

        return jsonResponse(
            data,
            response.status
        );

    } catch {

        return jsonResponse(
            { detail: "无法连接智能体作品服务" },
            502
        );
    }
}


export async function GET(
    request: Request,
    context: Context
) {
    return forwardAgentWork(request, context);
}


export async function PUT(
    request: Request,
    context: Context
) {
    return forwardAgentWork(request, context);
}


export async function DELETE(
    request: Request,
    context: Context
) {
    return forwardAgentWork(request, context);
}