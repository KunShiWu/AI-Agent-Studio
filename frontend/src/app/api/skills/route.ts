import {
    BACKEND_URL,
    authorizedHeaders,
    clearSession,
    jsonResponse,
} from "@/lib/server/auth";


export async function GET(request: Request) {

    try {

        const authHeaders =
            await authorizedHeaders(request);

        if (authHeaders instanceof Response) {
            return authHeaders;
        }

        const response = await fetch(
            `${BACKEND_URL}/api/v1/skills`,
            {
                method: "GET",
                headers: authHeaders,
                cache: "no-store",
                signal: AbortSignal.timeout(15000),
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
            { detail: "无法获取技能列表" },
            502,
        );
    }
}