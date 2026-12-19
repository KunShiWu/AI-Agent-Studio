import { connection, NextResponse } from "next/server";
export async function GET() {
    await connection();

    try {
        const backendUrl = process.env.BACKEND_API_URL;

        if (!backendUrl) {
            throw new Error("BACKEND_API_URL 未配置");
        }

        const response = await fetch(
            `${backendUrl}/api/v1/health`,
            {
                method: "GET",
                cache: "no-store",
                signal: AbortSignal.timeout(5000),
            }
        );

        if (!response.ok) {
            throw new Error("后端服务响应异常");
        }

        const data = await response.json();

        return NextResponse.json(data, {
            headers: { "Cache-Control": "no-store" },
        });
    } catch (error) {
        console.error("后端连接失败：", error);

        return NextResponse.json(
            {
                status: "error",
                service: "backend",
                message: "无法连接后端服务",
            },
            {
                status: 503,
                headers: { "Cache-Control": "no-store" },
            }
        );
    }
}
