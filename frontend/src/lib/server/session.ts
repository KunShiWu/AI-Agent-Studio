import "server-only";

import { cookies } from "next/headers";

import {
    BACKEND_URL,
    SESSION_COOKIE,
} from "@/lib/server/auth";

import type {
    AuthUser,
} from "@/lib/auth-types";


type SessionResult =

    | {
        status: "authenticated";
        user: AuthUser;
    }

    | {
        status: "anonymous";
    }

    | {
        status: "error";
    };


export async function getSessionUser():
    Promise<SessionResult> {

    const cookieStore = await cookies();

    const token = cookieStore.get(
        SESSION_COOKIE
    )?.value;

    if (!token) {
        return {
            status: "anonymous",
        };
    }

    try {

        const response = await fetch(
            `${BACKEND_URL}/api/v1/auth/me`,
            {
                headers: {
                    Authorization: `Bearer ${token}`,
                },

                cache: "no-store",

                signal: AbortSignal.timeout(15000),
            }
        );

        if (response.status === 401) {
            return {
                status: "anonymous",
            };
        }

        if (!response.ok) {
            return {
                status: "error",
            };
        }

        const user: AuthUser =
            await response.json();

        return {
            status: "authenticated",
            user,
        };

    } catch {

        return {
            status: "error",
        };
    }
}