
import Link from "next/link";

import ChatPanel from "@/components/chat-panel";
import {
  ProtectedPage,
} from "@/components/protected-page";
export default function ChatPage() {
  return (
    <ProtectedPage>
    <main className="min-h-screen bg-slate-50 px-4 py-6">
      <div className="mx-auto mb-4 max-w-4xl">
        <Link
          href="/"
          className="text-sm text-slate-600 hover:text-blue-600"
        >
          ← 返回创作工作室
        </Link>
      </div>

      <ChatPanel />
    </main>
    </ProtectedPage>

  );
}
