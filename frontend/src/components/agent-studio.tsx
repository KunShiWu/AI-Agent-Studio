"use client";

import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
} from "react";

import type {
  AgentConfig,
  AgentStreamEvent,
  ToolCallRecord,
  ToolInfo,
  ToolListResponse,
} from "@/lib/agent-types";

import { streamAgent } from "@/lib/agent-stream";
import ToolCallCard from "@/components/tool-call-card";

const CATEGORY_NAMES: Record<string, string> = {
  math: "数学计算",
  creativity: "创意创作",
  nature: "自然科学",
};

const INITIAL_CONFIG: AgentConfig = {
  name: "植物探险家",
  role: "儿童植物科普老师",
  system_prompt:
    "使用简单有趣的语言介绍植物知识。" +
    "查询植物资料时使用植物百科工具。",
  tool_names: [],
};

export default function AgentStudio() {
  const [config, setConfig] =
    useState<AgentConfig>(INITIAL_CONFIG);

  const [tools, setTools] = useState<ToolInfo[]>([]);
  const [toolsLoading, setToolsLoading] = useState(true);
  const [toolsError, setToolsError] = useState("");
  const [reloadCount, setReloadCount] = useState(0);

  const [input, setInput] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const [model, setModel] = useState("");
  const [agentName, setAgentName] = useState("");

  const [enabledTools, setEnabledTools] =
    useState<string[]>([]);

  const [toolCalls, setToolCalls] =
    useState<ToolCallRecord[]>([]);

  const [running, setRunning] = useState(false);
  const [status, setStatus] = useState("等待运行");
  const [error, setError] = useState("");

  const controllerRef =
    useRef<AbortController | null>(null);

  // 1. 动态获取MCP工具列表
  useEffect(() => {
    const controller = new AbortController();

    async function loadTools() {
      try {
        const response = await fetch("/api/tools", {
          cache: "no-store",
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error("获取工具列表失败");
        }

        const data: ToolListResponse =
          await response.json();

        if (!controller.signal.aborted) {
          setTools(data.tools);
          setToolsError("");

          const availableNames = new Set(
            data.tools.map((tool) => tool.name)
          );

          setConfig((previous) => ({
            ...previous,
            tool_names: previous.tool_names.filter(
              (name) => availableNames.has(name)
            ),
          }));
        }
      } catch {
        if (!controller.signal.aborted) {
          setToolsError("工具服务连接失败，请重新加载。");
        }
      } finally {
        if (!controller.signal.aborted) {
          setToolsLoading(false);
        }
      }
    }

    void loadTools();

    return () => controller.abort();
  }, [reloadCount]);

  // 2. 页面卸载时取消Agent请求
  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  // 3. 更新智能体配置
  function updateConfig(
    updates: Partial<AgentConfig>
  ) {
    setConfig((previous) => ({
      ...previous,
      ...updates,
    }));
  }

  // 4. 装配或移除工具
  function toggleTool(name: string) {
    setConfig((previous) => ({
      ...previous,
      tool_names: previous.tool_names.includes(name)
        ? previous.tool_names.filter(
            (item) => item !== name
          )
        : [...previous.tool_names, name],
    }));
  }

  // 5. 处理Agent SSE事件
  function handleAgentEvent(
    event: AgentStreamEvent
  ) {
    switch (event.type) {
      case "start":
        setAgentName(event.data.agent_name);
        setModel(event.data.model);
        setEnabledTools(event.data.enabled_tools);
        setStatus("智能体正在处理任务");
        break;

      case "delta":
        setAnswer(
          (previous) => previous + event.data.content
        );
        setStatus("正在生成回答");
        break;

      case "answer_reset":
        setAnswer("");
        break;

      case "tool_start": {
        const record: ToolCallRecord = {
          ...event.data,
          result: null,
          status: "pending",
        };

        setToolCalls((previous) => [
          ...previous.filter(
            (item) => item.call_id !== record.call_id
          ),
          record,
        ]);

        setStatus(`正在调用工具：${record.name}`);
        break;
      }

      case "tool_end":
      case "tool_error":
        setToolCalls((previous) =>
          previous.map((record) =>
            record.call_id === event.data.call_id
              ? {
                  ...record,
                  result: event.data.result,
                  status: event.data.status,
                }
              : record
          )
        );

        setStatus(
          event.type === "tool_end"
            ? "工具执行完成"
            : "工具执行失败"
        );
        break;

      case "done":
        setAgentName(event.data.agent_name);
        setModel(event.data.model);
        setAnswer(event.data.answer);
        setEnabledTools(event.data.enabled_tools);
        setToolCalls(event.data.tool_calls);
        setStatus("运行完成");
        break;
    }
  }

  // 6. 运行智能体
  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    const message = input.trim();

    if (
      controllerRef.current ||
      !message ||
      !config.name.trim() ||
      !config.role.trim() ||
      toolsLoading ||
      toolsError
    ) {
      return;
    }

    const controller = new AbortController();
    controllerRef.current = controller;

    setQuestion(message);
    setAnswer("");
    setToolCalls([]);
    setEnabledTools([]);
    setError("");
    setModel("");
    setAgentName(config.name);
    setRunning(true);
    setStatus("正在初始化智能体");
    setInput("");

    try {
      await streamAgent(
        {
          config,
          message,
        },
        handleAgentEvent,
        controller.signal
      );
    } catch (error) {
      if (controller.signal.aborted) {
        setStatus("已停止运行");
      } else {
        setError(
          error instanceof Error
            ? error.message
            : "智能体运行失败"
        );

        setStatus("运行失败");
      }
    } finally {
      controllerRef.current = null;
      setRunning(false);
    }
  }

  // 7. 停止生成
  function stopAgent() {
    controllerRef.current?.abort();
  }

  // 8. 清空运行记录
  function clearResult() {
    if (controllerRef.current) {
      return;
    }

    setQuestion("");
    setAnswer("");
    setToolCalls([]);
    setEnabledTools([]);
    setError("");
    setModel("");
    setAgentName("");
    setStatus("等待运行");
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[380px_minmax(0,1fr)]">

      {/* 左侧：智能体配置 */}
      <section className="rounded-2xl border
                          border-slate-200 bg-white p-5">

        <h2 className="text-lg font-bold text-slate-800">
          智能体配置
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          设计角色、编写提示词、装配工具。
        </p>

        <fieldset
          disabled={running}
          className="mt-5 space-y-5 disabled:opacity-60"
        >
          <label className="block">
            <span className="text-sm font-medium text-slate-700">
              智能体名称
            </span>

            <input
              value={config.name}
              maxLength={50}
              onChange={(event) =>
                updateConfig({ name: event.target.value })
              }
              className="mt-2 w-full rounded-lg border
                         border-slate-200 p-3 text-slate-800"
            />
          </label>

          <label className="block">
            <span className="text-sm font-medium text-slate-700">
              角色设定
            </span>

            <input
              value={config.role}
              maxLength={200}
              onChange={(event) =>
                updateConfig({ role: event.target.value })
              }
              className="mt-2 w-full rounded-lg border
                         border-slate-200 p-3 text-slate-800"
            />
          </label>

          <label className="block">
            <span className="text-sm font-medium text-slate-700">
              Prompt 提示词
            </span>

            <textarea
              value={config.system_prompt}
              rows={5}
              maxLength={6000}
              onChange={(event) =>
                updateConfig({
                  system_prompt: event.target.value,
                })
              }
              className="mt-2 w-full resize-y rounded-lg
                         border border-slate-200 p-3
                         text-sm text-slate-800"
            />
          </label>

          <div className="border-t border-slate-200 pt-5">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-slate-800">
                MCP 工具
              </h3>

              <button
                type="button"
                disabled={toolsLoading}
                onClick={() => {
                  setToolsLoading(true);
                  setToolsError("");
                  setReloadCount((count) => count + 1);
                }}
                className="text-xs text-blue-600
                           disabled:opacity-50"
              >
                重新加载
              </button>
            </div>

            <p className="mt-2 text-xs text-slate-500">
              已装配 {config.tool_names.length} 个工具
            </p>

            {toolsLoading && (
              <p className="mt-3 text-sm text-slate-500">
                正在加载工具……
              </p>
            )}

            {toolsError && (
              <p className="mt-3 text-sm text-red-600">
                {toolsError}
              </p>
            )}

            <div className="mt-4 space-y-3">
              {tools.map((tool) => (
                <label
                  key={tool.name}
                  className={`flex cursor-pointer items-start
                              gap-3 rounded-xl border p-3 ${
                    config.tool_names.includes(tool.name)
                      ? "border-blue-400 bg-blue-50"
                      : "border-slate-200"
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={config.tool_names.includes(
                      tool.name
                    )}
                    onChange={() => toggleTool(tool.name)}
                    className="mt-1 h-4 w-4 accent-blue-600"
                  />

                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-slate-800">
                      {tool.display_name}
                    </p>

                    <p className="mt-1 text-xs text-slate-500">
                      {tool.summary}
                    </p>

                    <p className="mt-1 text-xs text-blue-600">
                      {CATEGORY_NAMES[tool.category] ??
                        tool.category}
                      {" · "}
                      {tool.name}
                    </p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          <details>
            <summary className="cursor-pointer text-sm text-slate-500">
              查看智能体 JSON 配置
            </summary>

            <pre className="mt-3 whitespace-pre-wrap
                            break-all rounded-lg bg-slate-50
                            p-3 text-xs text-slate-700">
              {JSON.stringify(config, null, 2)}
            </pre>
          </details>
        </fieldset>
      </section>

      {/* 右侧：智能体运行测试 */}
      <section className="flex min-h-[750px] min-w-0 flex-col
                          rounded-2xl border border-slate-200
                          bg-white">

        <header className="flex items-center justify-between
                           border-b border-slate-200 p-5">
          <div>
            <h2 className="font-bold text-slate-800">
              🤖 {agentName || config.name}
            </h2>

            <p className="mt-1 text-xs text-slate-500">
              {status}
            </p>
          </div>

          <button
            type="button"
            disabled={running}
            onClick={clearResult}
            className="rounded-lg border border-slate-200
                       px-3 py-2 text-sm text-slate-600
                       disabled:opacity-50"
          >
            清空记录
          </button>
        </header>

        <div className="flex-1 space-y-5 p-5">

          {!question && (
            <div className="rounded-xl bg-slate-50 p-8 text-center">
              <div className="text-5xl">🤖</div>

              <h3 className="mt-4 font-bold text-slate-700">
                开始测试你的智能体
              </h3>

              <p className="mt-2 text-sm text-slate-500">
                在左侧完成配置，再发送测试消息。
              </p>
            </div>
          )}

          {question && (
            <div className="flex justify-end">
              <div className="max-w-[90%] whitespace-pre-wrap
                              break-words rounded-2xl
                              bg-blue-600 p-4 text-white">
                {question}
              </div>
            </div>
          )}

          {toolCalls.length > 0 && (
            <div className="space-y-3">
              <h3 className="text-sm font-medium text-slate-600">
                工具调用过程
              </h3>

              {toolCalls.map((record) => (
                <ToolCallCard
                  key={record.call_id}
                  record={record}
                  displayName={
                    tools.find(
                      (tool) => tool.name === record.name
                    )?.display_name ?? record.name
                  }
                  running={running}
                />
              ))}
            </div>
          )}

          {(answer || running) && (
            <div className="rounded-xl bg-slate-50 p-4">
              <p className="mb-3 text-sm font-medium text-slate-700">
                智能体回答
              </p>

              <div className="whitespace-pre-wrap break-words
                              leading-7 text-slate-800">
                {answer || "正在处理任务……"}

                {running && (
                  <span className="animate-pulse text-blue-600">
                    ▍
                  </span>
                )}
              </div>
            </div>
          )}

          {model && (
            <p className="text-xs text-slate-400">
              模型：{model} · 实际装配工具：
              {enabledTools.length} 个
            </p>
          )}

          {error && (
            <div
              role="alert"
              className="rounded-lg bg-red-50 p-3
                         text-sm text-red-600"
            >
              {error}
            </div>
          )}
        </div>

        {/* 输入区域 */}
        <form
          onSubmit={handleSubmit}
          className="border-t border-slate-200 p-4"
        >
          <textarea
            aria-label="智能体测试消息"
            value={input}
            onChange={(event) =>
              setInput(event.target.value)
            }
            rows={3}
            maxLength={4000}
            placeholder="请输入你想让智能体完成的任务……"
            className="w-full resize-none rounded-xl
                       border border-slate-200 p-3
                       text-sm text-slate-800 outline-none"
          />

          <div className="mt-3 flex items-center justify-between">
            <span className="text-xs text-slate-400">
              {input.length} / 4000
            </span>

            {running ? (
              <button
                type="button"
                onClick={stopAgent}
                className="rounded-lg bg-slate-700 px-5
                           py-2 text-sm text-white"
              >
                ■ 停止运行
              </button>
            ) : (
              <button
                type="submit"
                disabled={
                  !input.trim() ||
                  !config.name.trim() ||
                  !config.role.trim() ||
                  toolsLoading ||
                  Boolean(toolsError)
                }
                className="rounded-lg bg-blue-600 px-5
                           py-2 text-sm text-white
                           hover:bg-blue-700
                           disabled:opacity-50"
              >
                运行智能体 ↑
              </button>
            )}
          </div>

          <p className="mt-3 text-center text-xs text-slate-400">
            当前为单轮调试模式，AI生成内容需要核实。
          </p>
        </form>
      </section>
    </div>
  );
}