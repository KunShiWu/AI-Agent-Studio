
import { NextResponse } from "next/server";
import {
    authorizedHeaders,
    clearSession,
    jsonResponse,
} from "@/lib/server/auth";


export async function POST(request: Request) {
    const authHeaders =
        await authorizedHeaders(
            request,
            {
                "Content-Type": "application/json",
                Accept: "text/event-stream",
            }
        );

    if (authHeaders instanceof Response) {
        return authHeaders;
    }
    try {
        const backendUrl = process.env.BACKEND_API_URL;

        if (!backendUrl) {
            throw new Error("BACKEND_API_URL 未配置");
        }

        const body = await request.text();

        const response = await fetch(
            `${backendUrl}/api/v1/chat/stream`,
            {
                method: "POST",

                headers: authHeaders,
                body,
                cache: "no-store",
                signal: request.signal,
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

        if (!response.ok) {
            return NextResponse.json(
                { message: "聊天请求失败" },
                { status: response.status }
            );
        }

        if (
            !response.body ||
            !response.headers
                .get("content-type")
                ?.includes("text/event-stream")
        ) {
            return NextResponse.json(
                { message: "后端未返回有效的流式数据" },
                { status: 502 }
            );
        }

        return new Response(response.body, {
            headers: {
                "Content-Type": "text/event-stream; charset=utf-8",
                "Cache-Control": "no-cache, no-transform",
                "X-Accel-Buffering": "no",
            },
        });
    } catch (error) {
        console.error("流式聊天转发失败：", error);

        return NextResponse.json(
            { message: "无法连接后端聊天服务" },
            { status: 503 }
        );
    }
}
