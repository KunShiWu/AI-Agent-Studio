
import BackendStatus from "@/components/backend-status";
import Link from "next/link";
export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-slate-50 p-8">
      <div className="rounded-3xl bg-white p-12 text-center shadow-lg">
        <div className="mb-6 text-6xl">🤖</div>

        <h1 className="text-4xl font-bold text-slate-800">
          AI 智能体创作工作室
        </h1>

        <p className="mt-4 text-lg text-slate-500">
          AI Agent Studio
        </p>

        <p className="mt-6 text-slate-600">
          设计你的角色，装配你的技能，创造属于你的智能体。
        </p>

        <div className="mt-8 flex flex-wrap justify-center gap-3">
          {["Prompt", "Skill", "MCP", "Agent"].map((item) => (
            <span
              key={item}
              className="rounded-full bg-blue-50 px-4 py-2 text-blue-600"
            >
              {item}
            </span>
          ))}
        </div>
            <div>
            <BackendStatus />
            </div>
        <div>
        <Link
        href="/chat"
        className="mt-6 inline-block rounded-xl bg-blue-600
                  px-6 py-3 font-medium text-white
                  hover:bg-blue-700"
      >
        开始 AI 聊天
      </Link>
        </div>
        <div>
        <Link
        href="/studio"
        className="mt-3 block rounded-xl bg-indigo-600
                  px-6 py-3 font-medium text-white
                  hover:bg-indigo-700"
      >
        开始创作智能体
      </Link>
        </div>
      
      </div>

      
    </main>
  );
}
