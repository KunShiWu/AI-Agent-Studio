
"use client";

import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
} from "react";

import { streamChat } from "@/lib/chat-stream";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  model?: string;
  status?: "generating" | "completed" | "stopped" | "error";
}

export default function ChatPanel() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState("");

  const controllerRef = useRef<AbortController | null>(null);
  const nextMessageId = useRef(0);
  const messageListRef = useRef<HTMLDivElement | null>(null);

  // 新消息出现时滚动到底部
  useEffect(() => {
    const container = messageListRef.current;

    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  }, [messages]);

  // 页面卸载时取消正在执行的请求
  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  function updateMessage(
    id: string,
    updates: Partial<Message>
  ) {
    setMessages((previous) =>
      previous.map((message) =>
        message.id === id
          ? { ...message, ...updates }
          : message
      )
    );
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const content = input.trim();

    if (
      !content ||
      content.length > 4000 ||
      controllerRef.current
    ) {
      return;
    }

    const userMessage: Message = {
      id: `message-${++nextMessageId.current}`,
      role: "user",
      content,
    };

    const assistantId = `message-${++nextMessageId.current}`;

    const assistantMessage: Message = {
      id: assistantId,
      role: "assistant",
      content: "",
      status: "generating",
    };

    const controller = new AbortController();
    controllerRef.current = controller;

    setMessages((previous) => [
      ...previous,
      userMessage,
      assistantMessage,
    ]);

    setInput("");
    setError("");
    setIsGenerating(true);

    try {
      await streamChat(
        content,
        {
          onStart(model) {
            updateMessage(assistantId, { model });
          },

          onDelta(delta) {
            setMessages((previous) =>
              previous.map((message) =>
                message.id === assistantId
                  ? {
                      ...message,
                      content: message.content + delta,
                    }
                  : message
              )
            );
          },

          onDone() {
            updateMessage(assistantId, {
              status: "completed",
            });
          },
        },
        controller.signal
      );
    } catch {
      if (controller.signal.aborted) {
        updateMessage(assistantId, {
          status: "stopped",
        });
      } else {
        updateMessage(assistantId, {
          status: "error",
        });

        setError("AI服务暂时不可用，请重新尝试。");
      }
    } finally {
      controllerRef.current = null;
      setIsGenerating(false);
    }
  }

  function stopGenerating() {
    controllerRef.current?.abort();
  }

  function clearChat() {
    if (controllerRef.current) {
      return;
    }

    setMessages([]);
    setInput("");
    setError("");
  }

  return (
    <div className="mx-auto flex h-[85vh] w-full max-w-4xl
                    flex-col overflow-hidden rounded-2xl
                    border border-slate-200 bg-white shadow-sm">

      {/* 聊天顶部 */}
      <header className="flex items-center justify-between
                         border-b border-slate-200 p-5">
        <div>
          <h1 className="text-xl font-bold text-slate-800">
            🤖 AI 学习助手
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            AI 智能体创作工作室 · 基础聊天
          </p>
        </div>

        <button
          type="button"
          onClick={clearChat}
          disabled={isGenerating}
          className="rounded-lg border border-slate-200
                     px-4 py-2 text-sm text-slate-600
                     hover:bg-slate-100
                     disabled:opacity-50"
        >
          ＋ 新建聊天
        </button>
      </header>

      {/* 聊天消息区域 */}
      <div
        ref={messageListRef}
        className="flex-1 space-y-6 overflow-y-auto p-6"
      >
        {messages.length === 0 && (
          <div className="flex h-full flex-col items-center
                          justify-center text-center">
            <div className="mb-4 text-6xl">🤖</div>

            <h2 className="text-2xl font-bold text-slate-800">
              你好，很高兴认识你！
            </h2>

            <p className="mt-3 text-slate-500">
              有什么有趣的问题想和我一起探索？
            </p>

            <div className="mt-6 flex flex-wrap justify-center gap-3">
              {[
                "什么是AI智能体？",
                "什么是Prompt？",
                "MCP有什么作用？",
              ].map((question) => (
                <button
                  key={question}
                  type="button"
                  onClick={() => setInput(question)}
                  className="rounded-xl bg-blue-50 px-4
                             py-3 text-sm text-blue-600
                             hover:bg-blue-100"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex gap-3 ${
              message.role === "user"
                ? "justify-end"
                : "justify-start"
            }`}
          >
            {message.role === "assistant" && (
              <div className="flex h-10 w-10 shrink-0
                              items-center justify-center
                              rounded-xl bg-blue-100">
                🤖
              </div>
            )}

            <div className="max-w-[85%]">
              <div
                className={`whitespace-pre-wrap break-words
                            rounded-2xl px-5 py-3 leading-7 ${
                  message.role === "user"
                    ? "bg-blue-600 text-white"
                    : "bg-slate-100 text-slate-800"
                }`}
              >
                {message.content ||
                  (message.status === "generating"
                    ? "正在生成回答……"
                    : message.status === "stopped"
                    ? "已停止生成"
                    : "未能获取回答")}

                {message.status === "generating" &&
                  message.content && (
                    <span className="animate-pulse text-blue-600">
                      ▍
                    </span>
                  )}
              </div>

              {message.role === "assistant" && (
                <div className="mt-1 text-xs text-slate-400">
                  {message.model}

                  {message.status === "stopped" && " · 已停止"}
                  {message.status === "error" && " · 生成失败"}
                </div>
              )}
            </div>

            {message.role === "user" && (
              <div className="flex h-10 w-10 shrink-0
                              items-center justify-center
                              rounded-xl bg-slate-200">
                👤
              </div>
            )}
          </div>
        ))}
      </div>

      {/* 错误提示 */}
      {error && (
        <div
          role="alert"
          className="mx-5 mb-3 rounded-lg bg-red-50
                     p-3 text-sm text-red-600"
        >
          {error}
        </div>
      )}

      {/* 消息输入区域 */}
      <form
        onSubmit={handleSubmit}
        className="border-t border-slate-200 p-4"
      >
        <div className="rounded-xl border border-slate-200 p-3">
          <textarea
            aria-label="聊天消息"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="请输入你想询问的问题……"
            rows={3}
            maxLength={4000}
            className="w-full resize-none bg-transparent
                       text-slate-800 outline-none"
          />

          <div className="mt-2 flex items-center justify-between">
            <span className="text-xs text-slate-400">
              {input.length} / 4000
            </span>

            {isGenerating ? (
              <button
                type="button"
                onClick={stopGenerating}
                className="rounded-lg bg-slate-700
                           px-5 py-2 text-sm text-white
                           hover:bg-slate-800"
              >
                ■ 停止生成
              </button>
            ) : (
              <button
                type="submit"
                disabled={!input.trim()}
                className="rounded-lg bg-blue-600 px-5
                           py-2 text-sm text-white
                           hover:bg-blue-700
                           disabled:opacity-50"
              >
                发送 ↑
              </button>
            )}
          </div>
        </div>

        <p className="mt-3 text-center text-xs text-slate-400">
          AI生成的内容可能存在错误，请注意核实。
        </p>
      </form>
    </div>
  );
}
