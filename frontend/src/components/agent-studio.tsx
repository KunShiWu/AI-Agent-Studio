"use client";

import {
  useEffect,
  useRef,
  useState,
  useMemo,
  type FormEvent,
} from "react";
import Link from "next/link";
import {
  buildMemoryHistory,
  MAX_MEMORY_TURNS,
} from "@/lib/agent-memory";

import {
  eventToTrace,
  type RunTraceItem,
} from "@/lib/agent-trace";

import AgentRunTrace from "@/components/agent-run-trace";
import type {
    CreationMode,
    LoadedSkill,
  } from "@/lib/agent-types";
  import type {
    AgentConfig,
    AgentHistoryTurn,
    AgentWorkSaveRequest,
    AgentWorkResponse,
    AgentStreamEvent,
    ToolCallRecord,
    ToolInfo,
    ToolListResponse,
} from "@/lib/agent-types";

import { streamAgent } from "@/lib/agent-stream";
import ToolCallCard from "@/components/tool-call-card";
import SkillSelector from "@/components/skill-selector";
import { PromptPreview } from "@/components/prompt-preview";


const CATEGORY_NAMES: Record<string, string> = {
  math: "数学计算",
  creativity: "创意创作",
  nature: "自然科学",
  language: "语言学习",
};


const INITIAL_CONFIG: AgentConfig = {
    name: "植物探险家",
    role: "儿童植物科普老师",
    system_prompt:
      "使用简单有趣的语言介绍植物知识。" +
      "查询植物资料时使用植物百科工具。",
    tool_names: [],
    skills: [],
  };

  export default function AgentStudio({
    initialWork,
    initialConfig,
    initialMode,
    presentation = false,
  }: {
    initialWork?: AgentWorkResponse;
    initialConfig?: AgentConfig;
    initialMode?: CreationMode;
    presentation?: boolean;
  }) {

    const [config, setConfig] =
        useState<AgentConfig>(
            initialWork?.config ??
            initialConfig ??
            INITIAL_CONFIG
        );
    const [workId, setWorkId] =
        useState<string | null>(
            initialWork?.id ?? null
        );

  const [tools, setTools] = useState<ToolInfo[]>([]);
  const [toolsLoading, setToolsLoading] = useState(true);
  const [toolsError, setToolsError] = useState("");
  const [reloadCount, setReloadCount] = useState(0);

  const [input, setInput] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [chatHistory, setChatHistory] =
  useState<AgentHistoryTurn[]>([]);

const [memoryEnabled, setMemoryEnabled] =
  useState(true);

const [currentTurnCommitted, setCurrentTurnCommitted] =
  useState(false);

const [receivedHistoryTurns, setReceivedHistoryTurns] =
  useState<number | null>(null);

const memoryHistory = useMemo(
  () => memoryEnabled
    ? buildMemoryHistory(chatHistory)
    : [],
  [chatHistory, memoryEnabled]
);

const previousTurns = currentTurnCommitted
  ? chatHistory.slice(0, -1)
  : chatHistory;
  const [model, setModel] = useState("");
  const [agentName, setAgentName] = useState("");

  const [enabledTools, setEnabledTools] =
    useState<string[]>([]);

  const [toolCalls, setToolCalls] =
    useState<ToolCallRecord[]>([]);
    const [saving, setSaving] = useState(false);

    const [saveMessage, setSaveMessage] =
        useState("");
    
    const [saveError, setSaveError] =
        useState("");
    const [runTrace, setRunTrace] =
        useState<RunTraceItem[]>([]);
    const [running, setRunning] = useState(false);
    const [status, setStatus] = useState("等待运行");
    const [error, setError] = useState("");
    const [mode, setMode] =
        useState<CreationMode>(
            initialWork?.creation_mode ??
            initialMode ??
            "basic"
        );
        const [showDemoTrace, setShowDemoTrace] =
        useState(false);
      
      const showRunDetails =
        mode === "advanced" &&
        (!presentation || showDemoTrace);
  const [loadedSkills, setLoadedSkills] =
  useState<LoadedSkill[]>([]);
  const controllerRef =
    useRef<AbortController | null>(null);
    const invalidSkillSteps = config.skills.some(
        (skill) =>
          skill.custom_steps !== null &&
          (
            skill.custom_steps.length < 1 ||
            skill.custom_steps.length > 12 ||
            skill.custom_steps.some(
              (step) => !step.trim() || step.length > 500
            )
          )
      );
      const unavailableToolNames =
    config.tool_names.filter(
        (name) =>
            !tools.some(
                (tool) => tool.name === name
            )
    );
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
    const traceItem = eventToTrace(event);

if (traceItem) {
  setRunTrace((previous) => [
    ...previous,
    traceItem,
  ]);
}
    switch (event.type) {
        case "skill_loaded":
        setLoadedSkills((previous) => [
            ...previous.filter(
            (skill) =>
                skill.skill_id !== event.data.skill_id
            ),
            event.data,
        ]);

        setStatus(
            `已加载技能：${event.data.display_name}`
        );

        break;
        case "start":
          setReceivedHistoryTurns(
            event.data.history_turns ?? null
          );
        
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
        setLoadedSkills(event.data.loaded_skills ?? []);
        setStatus("运行完成");
        break;
    }
  }
  async function handleSave() {

    if (
        saving ||
        running ||
        !config.name.trim() ||
        !config.role.trim() ||
        toolsLoading ||
        toolsError ||
        unavailableToolNames.length > 0 ||
        invalidSkillSteps
    ) {
        return;
    }

    setSaving(true);
    setSaveMessage("");
    setSaveError("");

    try {

        const isEditing = workId !== null;

        const payload: AgentWorkSaveRequest = {
            config,
            creation_mode: mode,
        };

        const response = await fetch(

            isEditing
                ? `/api/agents/${workId}`
                : "/api/agents",

            {
                method: isEditing
                    ? "PUT"
                    : "POST",

                headers: {
                    "Content-Type": "application/json",
                },

                body: JSON.stringify(payload),
            }
        );

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                typeof data.detail === "string"
                    ? data.detail
                    : "保存失败，请检查智能体配置"
            );
        }

        const work: AgentWorkResponse = data;

        setWorkId(work.id);

        setConfig(work.config);

        setMode(work.creation_mode);

        setSaveMessage(
            isEditing
                ? `已更新作品：${work.config.name}`
                : `已创建作品：${work.config.name}`
        );

    } catch (err) {

        setSaveError(
            err instanceof Error
                ? err.message
                : "保存失败，请重试"
        );

    } finally {

        setSaving(false);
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
        toolsError ||
        saving ||
        unavailableToolNames.length > 0 ||
        invalidSkillSteps
      ) {
        return;
      }
    const controller = new AbortController();
    controllerRef.current = controller;

    setQuestion(message);
    setAnswer("");
    setCurrentTurnCommitted(false);
    setReceivedHistoryTurns(null);
    setToolCalls([]);
    setLoadedSkills([]);
    setEnabledTools([]);
    setError("");
    setModel("");
    setAgentName(config.name);
    setRunTrace([
      {
        title: "发起智能体运行请求",
        tone: "info",
      },
    ]);
    setRunning(true);
    setStatus("正在初始化智能体");
    setInput("");

    try {
      const result = await streamAgent(
        {
          config,
          message,
          history: memoryHistory,
        },
        handleAgentEvent,
        controller.signal
      );
    
    
      if (!controller.signal.aborted) {

        setChatHistory((previous) => [
          ...previous,
          {
            question: message,
            answer: result.answer,
          },
        ]);
      
        setCurrentTurnCommitted(true);
      }
    } catch (error) {

      if (controller.signal.aborted) {
    
        setStatus("已停止运行");
    
        setRunTrace((previous) => [
          ...previous,
          {
            title: "已停止等待运行结果",
            tone: "stopped",
          },
        ]);
    
      } else {
    
        setError(
          error instanceof Error
            ? error.message
            : "智能体运行失败"
        );
    
        setStatus("运行失败");
    
        setRunTrace((previous) => [
          ...previous,
          {
            title: "智能体运行失败",
            detail: "请查看页面错误提示后重试",
            tone: "error",
          },
        ]);
    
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
    setChatHistory([]);
    setReceivedHistoryTurns(null);
    setCurrentTurnCommitted(false);
    setInput("");
    setToolCalls([]);
    setLoadedSkills([]);
    setEnabledTools([]);
    setError("");
    setModel("");
    setAgentName("");
    setRunTrace([]);
    setStatus("等待运行");
  }
  return (
    <div className={
      presentation
        ? "space-y-5"
        : "grid gap-6 lg:grid-cols-[380px_minmax(0,1fr)]"
    }>
      {presentation && (

<section className="rounded-2xl border border-violet-100
                    bg-white p-6">

  <div className="flex flex-wrap items-center gap-4">

    <span aria-hidden="true" className="text-5xl">
      🤖
    </span>

    <div className="min-w-0 flex-1">

      <h1 className="break-words text-3xl
                     font-bold text-slate-800">
        {config.name}
      </h1>

      <p className="mt-2 break-words text-slate-600">
        {config.role}
      </p>

    </div>

  </div>

  <div className="mt-5 flex flex-wrap gap-2">

    <span className="rounded-lg bg-violet-50
                     px-3 py-2 text-sm text-violet-700">
      已选择 {config.skills.length} 个技能
    </span>

    {config.tool_names.map((name) => (

      <span
        key={name}
        className="rounded-lg bg-blue-50
                   px-3 py-2 text-sm text-blue-700"
      >
        {tools.find(
          (tool) => tool.name === name
        )?.display_name ?? name}
      </span>

    ))}

    {config.tool_names.length === 0 && (
      <span className="rounded-lg bg-slate-100
                       px-3 py-2 text-sm text-slate-600">
        未装配外部工具
      </span>
    )}

  </div>

  {mode === "advanced" && (

    <label className="mt-4 flex items-center
                      gap-2 text-sm text-violet-700">

      <input
        type="checkbox"
        checked={showDemoTrace}
        onChange={(event) =>
          setShowDemoTrace(event.target.checked)
        }
        className="accent-violet-600"
      />

      显示运行详情

    </label>

  )}

  {toolsLoading && (
    <p role="status"
       className="mt-4 text-sm text-slate-500">
      正在检查工具……
    </p>
  )}

  {toolsError && (

    <div role="alert"
         className="mt-4 text-sm text-red-700">

      {toolsError}

      <button
        type="button"
        className="ml-2 underline"
        onClick={() => {
          setToolsLoading(true);
          setToolsError("");
          setReloadCount((count) => count + 1);
        }}
      >
        重新加载
      </button>

    </div>

  )}

  {!toolsLoading &&
    !toolsError &&
    unavailableToolNames.length > 0 && (

    <p role="alert"
       className="mt-4 text-sm text-amber-700">
      部分已选工具不可用，请返回编辑页面调整配置。
    </p>

  )}

  {invalidSkillSteps && (
    <p role="alert"
       className="mt-4 text-sm text-amber-700">
      技能步骤配置无效，请返回编辑页面修正。
    </p>
  )}

</section>

)}
{/* 左侧：智能体配置 */}
{!presentation && (
<section className="rounded-2xl border
                    border-slate-200 bg-white p-5">

        <h2 className="text-lg font-bold text-slate-800">
          智能体配置
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          设计角色、编写提示词、装配工具。
        </p>

        <fieldset
            disabled={running || saving}
            className="mt-5 space-y-5 disabled:opacity-60"
        >
        <div className="grid grid-cols-2 gap-2
                rounded-xl bg-slate-100 p-1">
        <button
            type="button"
            onClick={() => setMode("basic")}
            className={`rounded-lg p-2 text-sm ${
            mode === "basic"
                ? "bg-white font-medium text-violet-600 shadow-sm"
                : "text-slate-500"
            }`}
        >
            基础模式
        </button>

        <button
            type="button"
            onClick={() => setMode("advanced")}
            className={`rounded-lg p-2 text-sm ${
            mode === "advanced"
                ? "bg-white font-medium text-violet-600 shadow-sm"
                : "text-slate-500"
            }`}
        >
            进阶模式
        </button>
        </div>    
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
            {mode === "basic"
            ? "你希望智能体怎样回答？"
            : "Prompt 提示词"}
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
          <SkillSelector
            mode={mode}
            value={config.skills}
            onChange={(skills) =>
                updateConfig({ skills })
            }
            enabledToolNames={config.tool_names}
            availableTools={tools}
            disabled={running}
            />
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
{!toolsLoading &&
    !toolsError &&
    unavailableToolNames.map((name) => (

        <div
            key={name}
            className="mt-3 rounded-lg bg-amber-50
                       p-3 text-xs text-amber-700"
        >

            工具 {name} 当前不可用。

            <button
                type="button"
                onClick={() => toggleTool(name)}
                className="ml-2 underline"
            >
                移除
            </button>

        </div>

    ))}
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
          {mode === "advanced" && (
            <PromptPreview
                config={config}
                disabled={running}
            />
            )}
          {mode === "advanced" && (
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
            )}
          <div className="border-t border-slate-200 pt-5">

          <button
              type="button"
              onClick={handleSave}
              disabled={
                  saving ||
                  running ||
                  toolsLoading ||
                  !!toolsError ||
                  unavailableToolNames.length > 0 ||
                  invalidSkillSteps ||
                  !config.name.trim() ||
                  !config.role.trim()
              }
              className="w-full rounded-xl bg-violet-600
                        px-4 py-3 font-medium text-white
                        hover:bg-violet-700
                        disabled:cursor-not-allowed
                        disabled:opacity-50"
          >
             {saving
        ? "正在保存..."
        : workId
            ? "保存修改"
            : "保存为新作品"}
          </button>
          {workId && (

<Link
  href={`/showcase/${workId}`}
  target="_blank"
  rel="noopener noreferrer"
  className="mt-3 block rounded-xl border
             border-violet-200 px-4 py-3
             text-center text-sm text-violet-700"
>
  演示已保存的作品
</Link>

)}
          {saveMessage && (
              <p
                  role="status"
                  className="mt-3 text-sm text-emerald-600"
              >
                  {saveMessage}
              </p>
          )}

          {saveError && (
              <p
                  role="alert"
                  className="mt-3 text-sm text-red-600"
              >
                  {saveError}
              </p>
          )}

          </div>
          </fieldset>
    </section>
    )}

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

          <div className="flex flex-wrap items-center gap-3">

<label className="flex items-center gap-2
                  text-sm text-slate-600">

    <input
        type="checkbox"
        checked={memoryEnabled}
        disabled={running}

        onChange={(event) =>
            setMemoryEnabled(
                event.target.checked
            )
        }

        className="accent-violet-600"
    />

    短期记忆

</label>

<button
    type="button"
    disabled={running}
    onClick={clearResult}
    className="rounded-lg border border-slate-200
               px-3 py-2 text-sm text-slate-600
               disabled:opacity-50"
>
    清空对话
</button>

</div>
        </header>

        <div className="flex-1 space-y-5 p-5">
        <div className="rounded-lg bg-slate-50 p-3 text-xs text-slate-600">

<p>
  本次会话已完成 {chatHistory.length} 轮问答。
</p>

<p className="mt-1">
  {memoryEnabled
    ? `下一轮可携带 ${memoryHistory.length}/${MAX_MEMORY_TURNS} 轮历史`
    : "短期记忆已关闭，下次提问不携带历史问答"}
</p>

{showRunDetails && receivedHistoryTurns !== null && (
  <p className="mt-1 text-violet-700">
    最近一次运行后端已接收 {receivedHistoryTurns} 轮历史
    （{receivedHistoryTurns * 2} 条历史消息）。
  </p>
)}

</div>


{previousTurns.map((turn, index) => (

<div
    key={index}
    className="space-y-3 border-b
               border-slate-100 pb-5"
>

    {/* 历史用户消息 */}

    <div className="flex justify-end">

        <div className="max-w-[90%]
                        whitespace-pre-wrap
                        break-words rounded-2xl
                        bg-blue-600 p-3 text-white">

            {turn.question}

        </div>

    </div>


    {/* 历史智能体回答 */}

    <div className="rounded-xl bg-slate-50 p-4">

        <p className="mb-2 text-sm font-medium
                      text-slate-700">
            智能体回答
        </p>

        <p className="whitespace-pre-wrap
                      break-words text-slate-800">

            {turn.answer}

        </p>

    </div>

</div>

))}
          {!question && (
            <div className="rounded-xl bg-slate-50 p-8 text-center">
              <div className="text-5xl">🤖</div>

              <h3 className="mt-4 font-bold text-slate-700">
              {presentation
              ? `你好，我是${config.name}！`
              : "开始测试你的智能体"}
              </h3>

              <p className="mt-2 text-sm text-slate-500">
              {presentation
              ? "选择一个问题，或者输入你想完成的任务。"
              : "在左侧完成配置，再发送测试消息。"}
              </p>
              {presentation && (

<div className="mt-5 flex flex-wrap
                justify-center gap-2">

  {[
    "请介绍一下你自己。",
    "你能用哪些工具帮助我？",
    "请给我一个适合你的任务示例。",
  ].map((prompt) => (

    <button
      key={prompt}
      type="button"
      onClick={() => setInput(prompt)}
      className="rounded-xl border border-violet-200
                 bg-white px-3 py-2 text-sm text-violet-700"
    >
      {prompt}
    </button>

  ))}

</div>

)}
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
        {showRunDetails && (
          <AgentRunTrace
            items={runTrace}
            running={running}
          />
        )}
        {loadedSkills.length > 0 && (
        <div className="space-y-3">
            <h3 className="text-sm font-medium text-slate-600">
            已加载技能
            </h3>

            {loadedSkills.map((skill) => (
            <div
                key={skill.skill_id}
                className="rounded-xl border
                        border-violet-200
                        bg-violet-50 p-4"
            >
                <div className="flex items-center justify-between">
                <div>
                    <p className="text-sm font-medium
                                text-violet-700">
                    ✨ {skill.display_name}
                    </p>

                    {showRunDetails && (
                    <p className="mt-1 text-xs text-slate-500">
                        {skill.skill_id} · v{skill.version}
                    </p>
                    )}
                </div>

                <span className="rounded-full bg-white
                                px-2 py-1 text-xs
                                text-violet-600">
                    {skill.customized
                    ? "自定义技能"
                    : "默认技能"}
                </span>
                </div>

                {showRunDetails && (
                <details className="mt-3">
                    <summary className="cursor-pointer
                                        text-xs text-slate-600">
                    查看实际加载的执行步骤
                    </summary>

                    <ol className="mt-3 list-decimal space-y-2
                                pl-5 text-xs text-slate-700">
                    {skill.steps.map((step, index) => (
                        <li key={index}>{step}</li>
                    ))}
                    </ol>
                </details>
                )}

                {skill.missing_tools.length > 0 && (
                <p className="mt-3 text-xs text-amber-700">
                    部分推荐工具未装配。
                </p>
                )}
            </div>
            ))}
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
                  showDetails={showRunDetails}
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
                  Boolean(toolsError)||
                  saving ||
                  unavailableToolNames.length > 0 ||
                  invalidSkillSteps
                }
                className="rounded-lg bg-blue-600 px-5
                           py-2 text-sm text-white
                           hover:bg-blue-700
                           disabled:opacity-50"
              >
                运行智能体 ↑
                {invalidSkillSteps && (
                <p className="mt-2 text-xs text-red-500">
                    请检查技能执行步骤，步骤不能为空。
                </p>
                )} 
              </button>
              
            )}
          </div>

          <p className="mt-3 text-center text-xs text-slate-400">
            记忆仅保留在当前页面，AI 生成内容需要核实。
          </p>
        </form>
      </section>
    </div>
  );
}