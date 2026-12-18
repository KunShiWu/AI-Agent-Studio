import { NextRequest } from "next/server";

import {
    isSameOrigin,
    jsonResponse,
    clearSession,
} from "@/lib/server/auth";


export async function POST(
    request: NextRequest,
) {
    if (!isSameOrigin(request)) {
        return jsonResponse(
            { detail: "请求来源不合法" },
            403,
        );
    }

    const response = jsonResponse({
        success: true,
    });

    return clearSession(response);
}