import Link from "next/link";

import { ProtectedPage } from "@/components/protected-page";
import AgentEditor from "@/components/agent-editor";


type Props = {

    params: Promise<{ agentId: string }>;

};


async function EditContent({ params }: Props) {

    const { agentId } = await params;

    return (

        <main className="min-h-screen bg-slate-50
                         p-4 md:p-8">

            <div className="mx-auto max-w-7xl">

                <header className="mb-6">

                    <Link
                        href="/my-agents"
                        className="text-sm text-violet-600"
                    >
                        ← 返回我的智能体
                    </Link>

                    <h1 className="mt-4 text-3xl
                                   font-bold text-slate-800">
                        编辑智能体
                    </h1>

                </header>

                <AgentEditor
                    key={agentId}
                    agentId={agentId}
                />

            </div>

        </main>

    );
}


export default function EditAgentPage({ params }: Props) {

    return (

        <ProtectedPage>

            <EditContent params={params} />

        </ProtectedPage>

    );
}