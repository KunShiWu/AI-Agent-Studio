import Link from "next/link";

import { ProtectedPage } from "@/components/protected-page";

import AgentStudio from "@/components/agent-studio";

import {
    getAgentTemplate,
} from "@/lib/agent-templates";


type Props = {

    searchParams: Promise<{
        template?: string | string[];
    }>;

};


async function StudioContent({
    searchParams,
}: Props) {

    const query = await searchParams;

    const template =
        typeof query.template === "string"
            ? getAgentTemplate(query.template)
            : undefined;


    return (

        <main className="min-h-screen bg-slate-50
                         p-4 md:p-8">

            <div className="mx-auto max-w-7xl">

                <header className="mb-6">

                    <Link
                        href="/templates"
                        className="text-sm text-violet-600"
                    >
                        ← 智能体模板库
                    </Link>

                    <h1 className="mt-4 text-3xl
                                   font-bold text-slate-800">
                        AI 智能体创作工作室
                    </h1>

                    <p className="mt-2 text-sm
                                  text-slate-500">

                        {template
                            ? `正在使用模板：${template.config.name}`
                            : "设计你的角色，装配你的工具，创造属于你的智能体。"}

                    </p>

                    {template && (

                        <p className="mt-2 text-sm
                                      text-violet-700">

                            试试：{template.example}

                        </p>

                    )}

                </header>


                {query.template !== undefined && !template ? (

                    <div
                        role="alert"
                        className="rounded-xl border
                                   border-amber-200
                                   bg-amber-50 p-5
                                   text-amber-800"
                    >
                        该模板不存在，请返回模板库重新选择。
                    </div>

                ) : (

                    <AgentStudio
                        key={template?.id ?? "default"}
                        initialConfig={template?.config}
                        initialMode={template?.creation_mode}
                    />

                )}

            </div>

        </main>

    );
}


export default function StudioPage({
    searchParams,
}: Props) {

    return (

        <ProtectedPage>

            <StudioContent
                searchParams={searchParams}
            />

        </ProtectedPage>

    );
}