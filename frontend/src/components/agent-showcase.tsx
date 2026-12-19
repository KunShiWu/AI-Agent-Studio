"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";

import AgentEditor from "@/components/agent-editor";

export default function AgentShowcase({
  agentId,
}: {
  agentId: string;
}) {

  const containerRef = useRef<HTMLDivElement>(null);

  const [isFullscreen, setIsFullscreen] =
    useState(false);

  const [fullscreenError, setFullscreenError] =
    useState("");

  // 1. 监听全屏状态
  useEffect(() => {

    function handleFullscreenChange() {
      setIsFullscreen(
        document.fullscreenElement === containerRef.current
      );
    }

    document.addEventListener(
      "fullscreenchange",
      handleFullscreenChange
    );

    return () => {
      document.removeEventListener(
        "fullscreenchange",
        handleFullscreenChange
      );
    };

  }, []);

  // 2. 切换全屏
  async function toggleFullscreen() {

    const container = containerRef.current;

    if (!container) return;

    setFullscreenError("");

    try {

      if (document.fullscreenElement === container) {
        await document.exitFullscreen();
      } else {
        await container.requestFullscreen();
      }

    } catch {
      setFullscreenError(
        "无法进入或退出全屏，可尝试浏览器的 F11。"
      );
    }

  }

  return (
    <div
      ref={containerRef}
      className={`bg-slate-50 p-4 md:p-8 ${
        isFullscreen
          ? "h-screen overflow-y-auto"
          : "min-h-screen"
      }`}
    >

      <div className="mx-auto max-w-5xl">

        <header className="mb-5 flex flex-wrap
                           items-center justify-between gap-3">

          <Link
            href="/my-agents"
            className="text-sm text-violet-600"
          >
            ← 我的智能体
          </Link>

          <div className="flex flex-wrap gap-2">

            <Link
              href={`/studio/${encodeURIComponent(agentId)}`}
              className="rounded-lg border bg-white
                         px-4 py-2 text-sm text-slate-700"
            >
              继续编辑
            </Link>

            <button
              type="button"
              onClick={() => void toggleFullscreen()}
              className="rounded-lg bg-violet-600
                         px-4 py-2 text-sm text-white"
            >
              {isFullscreen ? "退出全屏" : "全屏展示"}
            </button>

          </div>

        </header>

        {fullscreenError && (
          <p role="status"
             className="mb-4 text-sm text-amber-700">
            {fullscreenError}
          </p>
        )}

        <AgentEditor
          key={agentId}
          agentId={agentId}
          presentation
        />

      </div>

    </div>
  );
}