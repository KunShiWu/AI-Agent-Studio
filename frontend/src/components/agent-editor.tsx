"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import AgentStudio from "@/components/agent-studio";

import type {
    AgentWorkResponse,
} from "@/lib/agent-types";


export default function AgentEditor({
    agentId,
    presentation = false,
  }: {
    agentId: string;
    presentation?: boolean;
  }) {

    const router = useRouter();

    const [work, setWork] =
        useState<AgentWorkResponse | null>(null);

    const [error, setError] =
        useState("");

    const [reloadCount, setReloadCount] =
        useState(0);


    useEffect(() => {

        const controller = new AbortController();

        async function loadWork() {

            try {

                const response = await fetch(
                    `/api/agents/${encodeURIComponent(agentId)}`,
                    {
                        cache: "no-store",

                        signal: controller.signal,
                    }
                );

                if (controller.signal.aborted) {
                    return;
                }

                if (response.status === 401) {

                    router.replace("/login");

                    return;
                }

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        typeof data.detail === "string"
                            ? data.detail
                            : "加载智能体失败"
                    );
                }

                if (!controller.signal.aborted) {

                    setWork(data);

                    setError("");
                }

            } catch (err) {

                if (!controller.signal.aborted) {

                    setError(
                        err instanceof Error
                            ? err.message
                            : "加载智能体失败"
                    );
                }
            }
        }

        void loadWork();

        return () => controller.abort();

    }, [agentId, reloadCount, router]);


    if (error) {

        return (

            <div
                role="alert"
                className="rounded-xl bg-red-50
                           p-5 text-red-700"
            >

                {error}

                <button
                    type="button"
                    className="ml-4 underline"
                    onClick={() => {
                        setError("");

                        setReloadCount(
                            (count) => count + 1
                        );
                    }}
                >
                    重新加载
                </button>

            </div>
        );
    }


    if (!work) {

        return (

            <p
                role="status"
                className="py-16 text-center text-slate-500"
            >
                正在恢复智能体配置……
            </p>

        );
    }


    return (
        <AgentStudio
          key={work.id}
          initialWork={work}
          presentation={presentation}
        />
      );
}