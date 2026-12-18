import { NextResponse } from "next/server";

export async function GET() {
    try {
        const backendUrl = process.env.BACKEND_API_URL;

        if (!backendUrl) {
            throw new Error("BACKEND_API_URL 未配置");
        }

        const response = await fetch(
            `${backendUrl}/api/v1/tools`,
            {
                method: "GET",
                cache: "no-store",
                signal: AbortSignal.timeout(10000),
            }
        );

        if (!response.ok) {
            return NextResponse.json(
                { message: "获取工具列表失败" },
                { status: response.status }
            );
        }

        const data = await response.json();

        return NextResponse.json(data, {
            headers: {
                "Cache-Control": "no-store",
            },
        });
    } catch (error) {
        console.error("获取MCP工具失败：", error);

        return NextResponse.json(
            { message: "无法连接工具服务" },
            { status: 503 }
        );
    }
}