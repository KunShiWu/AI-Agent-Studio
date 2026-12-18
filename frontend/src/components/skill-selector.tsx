"use client";

import { useEffect, useState } from "react";

import type {
  CreationMode,
  SkillInfo,
  SkillListResponse,
  SkillSelection,
  ToolInfo,
} from "@/lib/agent-types";

interface Props {
  mode: CreationMode;
  value: SkillSelection[];
  onChange: (skills: SkillSelection[]) => void;
  enabledToolNames: string[];
  availableTools: ToolInfo[];
  disabled?: boolean;
}

const SKILL_ICONS: Record<string, string> = {
  "math-solving": "🧮",
  "plant-exploration": "🌱",
  "story-writing": "📖",
  "knowledge-explain": "📚",
  "guided-learning": "🧠",
  "quiz-learning": "❓",
  "plan-making": "📋",
  "creative-thinking": "💡",
};

export default function SkillSelector({
  mode,
  value,
  onChange,
  enabledToolNames,
  availableTools,
  disabled = false,
}: Props) {
  const [skills, setSkills] = useState<SkillInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reloadCount, setReloadCount] = useState(0);

  // 1. 动态获取公共技能
  useEffect(() => {
    const controller = new AbortController();

    async function loadSkills() {
      try {
        const response = await fetch("/api/skills", {
          cache: "no-store",
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error("获取技能失败");
        }

        const data: SkillListResponse =
          await response.json();

        if (!controller.signal.aborted) {
          setSkills(data.skills);
          setError("");
        }
      } catch {
        if (!controller.signal.aborted) {
          setError("技能库加载失败，请重新加载。");
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadSkills();

    return () => controller.abort();
  }, [reloadCount]);

  // 2. 装配或移除技能
  function toggleSkill(skillId: string) {
    if (value.some((item) => item.skill_id === skillId)) {
      onChange(
        value.filter((item) => item.skill_id !== skillId)
      );
    } else if (value.length < 8) {
      onChange([
        ...value,
        {
          skill_id: skillId,
          custom_steps: null,
        },
      ]);
    }
  }

  // 3. 更新自定义步骤
  function updateSteps(
    skillId: string,
    steps: string[] | null
  ) {
    onChange(
      value.map((item) =>
        item.skill_id === skillId
          ? {
              ...item,
              custom_steps: steps,
            }
          : item
      )
    );
  }

  // 4. 获取工具中文名称
  function getToolName(name: string) {
    return (
      availableTools.find(
        (tool) => tool.name === name
      )?.display_name ?? name
    );
  }

  const unavailableSelections = value.filter(
    (item) =>
      !skills.some(
        (skill) => skill.name === item.skill_id
      )
  );

  return (
    <section className="border-t border-slate-200 pt-5">
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-slate-800">
          Skill 技能卡片
        </h3>

        <button
          type="button"
          disabled={loading || disabled}
          onClick={() => {
            setLoading(true);
            setError("");
            setReloadCount((count) => count + 1);
          }}
          className="text-xs text-blue-600
                     disabled:opacity-50"
        >
          重新加载
        </button>
      </div>

      <p className="mt-2 text-xs text-slate-500">
        已装配 {value.length} 项技能
      </p>

      {loading && (
        <p className="mt-3 text-sm text-slate-500">
          正在加载技能……
        </p>
      )}

      {error && (
        <div className="mt-3 rounded-lg bg-red-50 p-3
                        text-sm text-red-600">
          {error}
        </div>
      )}

      {!loading && !error && skills.length === 0 && (
        <p className="mt-3 text-sm text-slate-500">
          技能库暂无可用技能。
        </p>
      )}

      {!loading &&
        !error &&
        unavailableSelections.map((item) => (
          <div
            key={item.skill_id}
            className="mt-3 rounded-lg bg-amber-50 p-3
                       text-xs text-amber-700"
          >
            技能 {item.skill_id} 已不可用。

            <button
              type="button"
              disabled={disabled}
              onClick={() => toggleSkill(item.skill_id)}
              className="ml-2 underline"
            >
              移除
            </button>
          </div>
        ))}

      <div className="mt-4 space-y-3">
        {skills.map((skill) => {
          const selection = value.find(
            (item) => item.skill_id === skill.name
          );

          const selected = Boolean(selection);

          const steps =
            selection?.custom_steps ?? skill.steps;

          const missingTools =
            skill.recommended_tools.filter(
              (name) => !enabledToolNames.includes(name)
            );

          return (
            <div
              key={skill.name}
              className={`rounded-xl border p-3 ${
                selected
                  ? "border-violet-400 bg-violet-50"
                  : "border-slate-200"
              }`}
            >
              <label className="flex cursor-pointer
                                items-start gap-3">
                <input
                  type="checkbox"
                  checked={selected}
                  disabled={
                    disabled ||
                    (!selected && value.length >= 8)
                  }
                  onChange={() => toggleSkill(skill.name)}
                  className="mt-1 h-4 w-4 accent-violet-600"
                />

                <div className="min-w-0 flex-1">
                  <p className="text-sm font-medium
                                text-slate-800">
                    {SKILL_ICONS[skill.name] ?? "✨"}{" "}
                    {skill.display_name}
                  </p>

                  <p className="mt-1 text-xs
                                text-slate-500">
                    {skill.description}
                  </p>

                  {mode === "advanced" && (
                    <p className="mt-1 text-xs
                                  text-violet-600">
                      {skill.name} · v{skill.version}
                    </p>
                  )}
                </div>
              </label>

              {selected && (
                <div className="mt-3 border-t
                                border-violet-200 pt-3">

                  {/* 技能步骤 */}
                  <details>
                    <summary className="cursor-pointer
                                        text-sm font-medium
                                        text-slate-700">
                      {mode === "advanced"
                        ? "编辑执行步骤"
                        : "查看执行步骤"}

                      {selection?.custom_steps !== null &&
                        selection !== undefined && (
                          <span className="ml-2 text-xs
                                           text-violet-600">
                            已自定义
                          </span>
                        )}
                    </summary>

                    <div className="mt-3 space-y-2">
                      {steps.map((step, index) => (
                        <div
                          key={index}
                          className="flex items-start gap-2"
                        >
                          <span className="mt-2 text-xs
                                           text-slate-500">
                            {index + 1}.
                          </span>

                          {mode === "advanced" ? (
                            <>
                              <textarea
                                aria-label={`步骤 ${index + 1}`}
                                value={step}
                                maxLength={500}
                                rows={2}
                                disabled={disabled}
                                onChange={(event) => {
                                  const newSteps =
                                    steps.map((item, i) =>
                                      i === index
                                        ? event.target.value
                                        : item
                                    );

                                  updateSteps(
                                    skill.name,
                                    newSteps
                                  );
                                }}
                                className="min-w-0 flex-1
                                           resize-y rounded-lg
                                           border border-slate-200
                                           bg-white p-2 text-xs
                                           text-slate-800"
                              />

                              <button
                                type="button"
                                disabled={
                                  disabled ||
                                  steps.length <= 1
                                }
                                onClick={() =>
                                  updateSteps(
                                    skill.name,
                                    steps.filter(
                                      (_, i) => i !== index
                                    )
                                  )
                                }
                                className="mt-2 text-xs
                                           text-red-500
                                           disabled:opacity-40"
                              >
                                删除
                              </button>
                            </>
                          ) : (
                            <p className="flex-1 text-xs
                                          leading-6
                                          text-slate-700">
                              {step}
                            </p>
                          )}
                        </div>
                      ))}

                      {mode === "advanced" && (
                        <button
                          type="button"
                          disabled={
                            disabled ||
                            steps.length >= 12
                          }
                          onClick={() =>
                            updateSteps(
                              skill.name,
                              [...steps, ""]
                            )
                          }
                          className="text-xs font-medium
                                     text-violet-600
                                     disabled:opacity-40"
                        >
                          ＋ 添加步骤
                        </button>
                      )}

                      {selection?.custom_steps !== null &&
                        selection !== undefined && (
                          <button
                            type="button"
                            disabled={disabled}
                            onClick={() =>
                              updateSteps(skill.name, null)
                            }
                            className="ml-3 text-xs
                                       text-slate-500"
                          >
                            恢复默认
                          </button>
                        )}

                      {mode === "advanced" &&
                        skill.notes && (
                          <div className="rounded-lg
                                          bg-white p-3">
                            <p className="mb-2 text-xs
                                          font-medium
                                          text-slate-600">
                              公共技能注意事项
                            </p>

                            <p className="whitespace-pre-wrap
                                          text-xs
                                          text-slate-500">
                              {skill.notes}
                            </p>
                          </div>
                        )}
                    </div>
                  </details>

                  {/* 推荐MCP工具 */}
                  {skill.recommended_tools.length > 0 && (
                    <div className="mt-3 rounded-lg
                                    bg-white p-3">
                      <p className="text-xs font-medium
                                    text-slate-600">
                        推荐搭配工具
                      </p>

                      <div className="mt-2 flex flex-wrap
                                      gap-2">
                        {skill.recommended_tools.map(
                          (toolName) => (
                            <span
                              key={toolName}
                              className={`rounded-full px-2
                                          py-1 text-xs ${
                                enabledToolNames.includes(
                                  toolName
                                )
                                  ? "bg-green-50 text-green-700"
                                  : "bg-amber-50 text-amber-700"
                              }`}
                            >
                              {getToolName(toolName)}
                              {enabledToolNames.includes(
                                toolName
                              )
                                ? " ✓"
                                : " · 未装配"}
                            </span>
                          )
                        )}
                      </div>

                      {missingTools.length > 0 && (
                        <p className="mt-2 text-xs
                                      text-amber-600">
                          可以继续运行，也可以在工具区域
                          装配推荐工具。
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}