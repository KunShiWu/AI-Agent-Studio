import { NextRequest } from "next/server";

import {
    BACKEND_URL,
    SESSION_COOKIE,
    jsonResponse,
    clearSession,
} from "@/lib/server/auth";


export async function GET(
    request: NextRequest,
) {
    const token = request.cookies.get(
        SESSION_COOKIE
    )?.value;

    if (!token) {
        return jsonResponse(
            { detail: "尚未登录" },
            401,
        );
    }

    try {

        const upstream = await fetch(
            `${BACKEND_URL}/api/v1/auth/me`,
            {
                headers: {
                    Authorization: `Bearer ${token}`,
                },

                cache: "no-store",

                signal: AbortSignal.timeout(15000),
            },
        );

        if (upstream.status === 401) {

            const response = jsonResponse(
                { detail: "登录已失效" },
                401,
            );

            return clearSession(response);
        }

        if (!upstream.ok) {
            return jsonResponse(
                { detail: "获取用户信息失败" },
                upstream.status,
            );
        }

        const user = await upstream.json();

        return jsonResponse(user);

    } catch {

        return jsonResponse(
            { detail: "无法连接认证服务" },
            502,
        );
    }
}