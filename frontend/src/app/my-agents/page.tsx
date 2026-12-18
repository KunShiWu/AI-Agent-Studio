import { ProtectedPage } from "@/components/protected-page";
import MyAgents from "@/components/my-agents";


export default function MyAgentsPage() {

    return (

        <ProtectedPage>

            <main className="min-h-screen bg-slate-50
                             p-4 md:p-8">

                <div className="mx-auto max-w-6xl">

                    <MyAgents />

                </div>

            </main>

        </ProtectedPage>

    );
}