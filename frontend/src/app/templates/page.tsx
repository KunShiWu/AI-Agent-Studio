import Link from "next/link";

import { ProtectedPage } from "@/components/protected-page";

import {
    AGENT_TEMPLATES,
} from "@/lib/agent-templates";


export default function TemplatesPage() {

    return (

        <ProtectedPage>

            <main className="min-h-screen bg-slate-50
                             p-4 md:p-8">

                <div className="mx-auto max-w-6xl">

                    {/* 页面标题 */}

                    <header className="mb-6 flex flex-wrap
                                       items-center
                                       justify-between gap-4">

                        <div>

                            <h1 className="text-3xl font-bold
                                           text-slate-800">
                                智能体模板库
                            </h1>

                            <p className="mt-2 text-sm
                                          text-slate-500">
                                选择一个模板，修改配置，
                                创造你的智能体。
                            </p>

                        </div>

                        <Link
                            href="/studio"
                            className="rounded-xl border
                                       bg-white px-4 py-2
                                       text-sm text-violet-700"
                        >
                            直接进入工作室
                        </Link>

                    </header>


                    {/* 模板卡片 */}

                    <div className="grid gap-5
                                    sm:grid-cols-2
                                    lg:grid-cols-3">

                        {AGENT_TEMPLATES.map((template) => (

                            <article
                                key={template.id}
                                className="flex min-w-0 flex-col
                                           rounded-2xl border
                                           border-slate-200
                                           bg-white p-5 shadow-sm"
                            >

                                {/* 图标与创作模式 */}

                                <div className="flex items-center
                                                justify-between
                                                gap-3">

                                    <span
                                        aria-hidden="true"
                                        className="text-4xl"
                                    >
                                        {template.icon}
                                    </span>

                                    <span className="rounded-full
                                                     bg-violet-50
                                                     px-3 py-1
                                                     text-xs
                                                     text-violet-700">

                                        {template.creation_mode === "advanced"
                                            ? "进阶模式"
                                            : "基础模式"}

                                    </span>

                                </div>


                                {/* 名称和介绍 */}

                                <h2 className="mt-4 text-lg
                                               font-bold
                                               text-slate-800">

                                    {template.config.name}

                                </h2>

                                <p className="mt-2 text-sm
                                              text-slate-500">

                                    {template.description}

                                </p>


                                {/* 技能和工具信息 */}

                                <div className="mt-4 flex flex-wrap
                                                gap-2 text-xs
                                                text-slate-600">

                                    <span className="rounded-lg
                                                     bg-slate-100
                                                     px-3 py-2">

                                        {template.config.skills.length}
                                        {" 个技能"}

                                    </span>

                                    <span className="rounded-lg
                                                     bg-slate-100
                                                     px-3 py-2">

                                        {template.config.tool_names.length}
                                        {" 个工具"}

                                    </span>

                                </div>


                                {/* 测试示例 */}

                                <div className="my-4 flex-1
                                                rounded-xl
                                                bg-slate-50 p-3
                                                text-sm
                                                text-slate-600">

                                    <p className="mb-1 font-medium
                                                  text-slate-800">
                                        可以试试
                                    </p>

                                    {template.example}

                                </div>


                                {/* 使用模板 */}

                                <Link
                                    href={`/studio?template=${template.id}`}
                                    className="block rounded-xl
                                               bg-violet-600
                                               px-4 py-3
                                               text-center text-sm
                                               font-medium text-white
                                               hover:bg-violet-700"
                                >
                                    使用模板
                                </Link>

                            </article>

                        ))}

                    </div>

                </div>

            </main>

        </ProtectedPage>

    );
}