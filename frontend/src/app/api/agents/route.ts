import {
    BACKEND_URL,
    authorizedHeaders,
    clearSession,
    jsonResponse,
} from "@/lib/server/auth";


async function forwardAgentWorks(request: Request) {

    const isPost = request.method === "POST";

    try {

        const authHeaders = await authorizedHeaders(
            request,
            isPost
                ? { "Content-Type": "application/json" }
                : undefined
        );

        if (authHeaders instanceof Response) {
            return authHeaders;
        }

        const query = isPost
            ? ""
            : new URL(request.url).search;

        const response = await fetch(
            `${BACKEND_URL}/api/v1/agents${query}`,
            {
                method: request.method,

                headers: authHeaders,

                body: isPost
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


export async function GET(request: Request) {

    return forwardAgentWorks(request);
}


export async function POST(request: Request) {

    return forwardAgentWorks(request);
}