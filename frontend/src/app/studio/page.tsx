import Link from "next/link";
import {
    ProtectedPage,
  } from "@/components/protected-page";
import AgentStudio from "@/components/agent-studio";

export default function StudioPage() {
  return (

    <ProtectedPage>

<main className="min-h-screen bg-slate-50 p-4 md:p-8">
      <div className="mx-auto max-w-7xl">

        <header className="mb-6">
          <Link
            href="/"
            className="text-sm text-slate-500 hover:text-blue-600"
          >
            ← 返回首页
          </Link>

          <h1 className="mt-4 text-3xl font-bold text-slate-800">
            AI 智能体创作工作室
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            设计你的角色，装配你的工具，
            创造属于你的智能体。
          </p>
        </header>

        <AgentStudio />
      </div>
    </main>
  </ProtectedPage>

  );
}