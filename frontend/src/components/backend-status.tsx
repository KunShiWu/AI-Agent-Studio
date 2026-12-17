
"use client";

import { useEffect, useState } from "react";

type Status = "checking" | "online" | "offline";

export default function BackendStatus() {
  const [status, setStatus] = useState<Status>("checking");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function checkBackend() {
      try {
        const response = await fetch("/api/health", {
          cache: "no-store",
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error("后端连接失败");
        }

        const data = await response.json();

        if (!controller.signal.aborted) {
          setStatus(
            data.status === "ok" ? "online" : "offline"
          );
        }
      } catch {
        if (!controller.signal.aborted) {
          setStatus("offline");
        }
      }
    }

    void checkBackend();

    return () => controller.abort();
  }, [attempt]);

  return (
    <div className="mt-8 flex flex-col items-center gap-3">
      <div className="flex items-center gap-2">
        <span
          className={`h-3 w-3 rounded-full ${
            status === "online"
              ? "bg-green-500"
              : status === "offline"
              ? "bg-red-500"
              : "bg-yellow-500"
          }`}
        />

        <span
          className={`text-sm ${
            status === "online"
              ? "text-green-600"
              : status === "offline"
              ? "text-red-600"
              : "text-yellow-600"
          }`}
        >
          {status === "online"
            ? "后端服务连接成功"
            : status === "offline"
            ? "后端服务连接失败"
            : "正在检测后端服务"}
        </span>
      </div>

      <button
        onClick={() => {
          setStatus("checking");
          setAttempt((value) => value + 1);
        }}
        disabled={status === "checking"}
        className="rounded-lg border border-slate-200
                   px-4 py-2 text-sm text-slate-600
                   hover:bg-slate-100
                   disabled:opacity-50"
      >
        重新检测
      </button>
    </div>
  );
}
