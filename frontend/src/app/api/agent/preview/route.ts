import {
    BACKEND_URL,
    authorizedHeaders,
    clearSession,
    jsonResponse,
} from "@/lib/server/auth";


export async function POST(request: Request) {

    try {

        const authHeaders =
            await authorizedHeaders(
                request,
                {
                    "Content-Type": "application/json",
                }
            );

        if (authHeaders instanceof Response) {
            return authHeaders;
        }

        const config = await request.json();

        const response = await fetch(
            `${BACKEND_URL}/api/v1/agent/preview`,
            {
                method: "POST",
                headers: authHeaders,
                body: JSON.stringify(config),
                cache: "no-store",
                signal: AbortSignal.timeout(20000),
            }
        );

        if (response.status === 401) {
            return clearSession(
                jsonResponse(
                    { detail: "登录已失效，请重新登录" },
                    401,
                )
            );
        }

        const data = await response.json();

        return jsonResponse(
            data,
            response.status,
        );

    } catch {

        return jsonResponse(
            { detail: "无法连接智能体预览服务" },
            502,
        );
    }
}