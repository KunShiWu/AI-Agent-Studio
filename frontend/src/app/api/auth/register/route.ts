import { NextRequest } from "next/server";

import {
    forwardAuth,
} from "@/lib/server/auth";


export async function POST(
    request: NextRequest,
) {
    return forwardAuth(
        request,
        "register",
    );
}