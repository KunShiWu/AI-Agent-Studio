import "server-only";
import { cookies } from "next/headers";
import {
    NextRequest,
    NextResponse,
} from "next/server";

import type {
    BackendTokenResponse,
} from "@/lib/auth-types";


export const BACKEND_URL =
    process.env.BACKEND_API_URL ||
    "http://127.0.0.1:8000";

const APP_ORIGIN = new URL(
    process.env.APP_ORIGIN ||
    "http://localhost:3000"
).origin;


export const SESSION_COOKIE =
    "studio_session";


const COOKIE_OPTIONS = {
    httpOnly: true,
    secure: APP_ORIGIN.startsWith("https://"),
    sameSite: "lax" as const,
    path: "/",
};


export function jsonResponse(
    data: unknown,
    status = 200,
) {
    return NextResponse.json(data, {
        status,
        headers: {
            "Cache-Control": "no-store",
        },
    });
}


export function isSameOrigin(
    request: Request,
): boolean {
    return (
        request.headers.get("origin")
        === APP_ORIGIN
    );
}


export function clearSession(
    response: NextResponse,
) {
    response.cookies.set(
        SESSION_COOKIE,
        "",
        {
            ...COOKIE_OPTIONS,
            maxAge: 0,
        }
    );

    return response;
}


export async function forwardAuth(
    request: NextRequest,
    action: "login" | "register",
) {
    if (!isSameOrigin(request)) {
        return jsonResponse(
            { detail: "请求来源不合法" },
            403,
        );
    }

    let body: unknown;

    try {
        body = await request.json();

    } catch {
        return jsonResponse(
            { detail: "请求格式错误" },
            400,
        );
    }

    try {

        const upstream = await fetch(
            `${BACKEND_URL}/api/v1/auth/${action}`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                },

                body: JSON.stringify(body),

                cache: "no-store",

                signal: AbortSignal.timeout(15000),
            }
        );

        const data = await upstream.json();

        if (!upstream.ok) {
            return jsonResponse(
                {
                    detail:
                        typeof data.detail === "string"
                            ? data.detail
                            : "认证请求失败",
                },
                upstream.status,
            );
        }

        if (action === "register") {
            return jsonResponse(
                data,
                upstream.status,
            );
        }

        const result = data as BackendTokenResponse;

        if (
            typeof result.access_token !== "string" ||
            !Number.isInteger(result.expires_in) ||
            result.expires_in <= 0 ||
            !result.user
        ) {
            return jsonResponse(
                { detail: "登录服务响应异常" },
                502,
            );
        }

        const response = jsonResponse({
            user: result.user,
        });

        response.cookies.set(
            SESSION_COOKIE,
            result.access_token,
            {
                ...COOKIE_OPTIONS,
                maxAge: result.expires_in,
            }
        );

        return response;

    } catch {

        return jsonResponse(
            { detail: "无法连接后端认证服务" },
            502,
        );
    }
}
export async function authorizedHeaders(
    request: Request,
    initialHeaders?: HeadersInit,
): Promise<Headers | NextResponse> {

    if (
        !["GET", "HEAD"].includes(request.method)
        && !isSameOrigin(request)
    ) {

        return jsonResponse(
            { detail: "请求来源不合法" },
            403,
        );
    }

    const cookieStore = await cookies();

    const token = cookieStore.get(
        SESSION_COOKIE
    )?.value;

    if (!token) {

        return jsonResponse(
            { detail: "请先登录" },
            401,
        );
    }

    const headers = new Headers(
        initialHeaders
    );

    headers.set(
        "Authorization",
        `Bearer ${token}`
    );

    return headers;
}