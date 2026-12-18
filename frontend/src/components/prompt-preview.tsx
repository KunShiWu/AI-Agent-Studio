"use client";

import { useState } from "react";

import type {
  AgentConfig,
  AgentPreviewResponse,
} from "@/lib/agent-types";

interface PromptPreviewProps {
  config: AgentConfig;
  disabled?: boolean;
}

export function PromptPreview({
  config,
  disabled = false,
}: PromptPreviewProps) {
  const [preview, setPreview] =
    useState<AgentPreviewResponse | null>(null);

  const [previewConfig, setPreviewConfig] =
    useState("");

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const currentConfig = JSON.stringify(config);

  const isStale =
    preview !== null &&
    previewConfig !== currentConfig;

  async function handlePreview() {
    setLoading(true);
    setError("");

    const snapshot = JSON.stringify(config);

    try {
      const response = await fetch(
        "/api/agent/preview",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: snapshot,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Prompt 预览失败，请检查配置"
        );
      }

      setPreview(data as AgentPreviewResponse);
      setPreviewConfig(snapshot);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "生成预览时发生错误"
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="space-y-4 rounded-xl border p-4">
      <div>
        <h3 className="font-semibold">
          Prompt 预览
        </h3>

        <p className="mt-1 text-sm text-gray-500">
          查看角色、提示词、Skill 和 MCP 工具的组合结果。
        </p>
      </div>

      <button
        type="button"
        disabled={disabled || loading}
        onClick={handlePreview}
        className="rounded-lg bg-blue-600
                   px-4 py-2 text-sm text-white
                   hover:bg-blue-700
                   disabled:opacity-50"
      >
        {loading ? "正在生成..." : "生成 Prompt 预览"}
      </button>

      {error && (
        <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
          {error}
        </p>
      )}

      {isStale && (
        <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-700">
          智能体配置已修改，请重新生成预览。
        </p>
      )}

      {preview && !isStale && (
        <div className="space-y-4">
          <div>
            <p className="mb-2 text-sm font-medium">
              实际装配工具
            </p>

            <div className="flex flex-wrap gap-2">
              {preview.enabled_tools.length === 0 && (
                <span className="text-sm text-gray-500">
                  未开启任何工具
                </span>
              )}

              {preview.enabled_tools.map((name) => (
                <span
                  key={name}
                  className="rounded-full bg-blue-50
                             px-3 py-1 text-xs text-blue-700"
                >
                  {name}
                </span>
              ))}
            </div>
          </div>

          <div>
            <p className="mb-2 text-sm font-medium">
              已加载技能
            </p>

            {preview.loaded_skills.length === 0 && (
              <p className="text-sm text-gray-500">
                未选择任何技能
              </p>
            )}

            <div className="space-y-2">
              {preview.loaded_skills.map((skill) => (
                <div
                  key={skill.skill_id}
                  className="rounded-lg border p-3"
                >
                  <div className="flex items-center gap-2">
                    <span className="font-medium">
                      {skill.display_name}
                    </span>

                    {skill.customized && (
                      <span className="text-xs text-blue-600">
                        已自定义
                      </span>
                    )}
                  </div>

                  <ol className="mt-2 list-decimal
                                 space-y-1 pl-5
                                 text-sm text-gray-600">
                    {skill.steps.map((step, index) => (
                      <li key={index}>{step}</li>
                    ))}
                  </ol>

                  {skill.missing_tools.length > 0 && (
                    <p className="mt-2 text-xs text-amber-600">
                      未开启推荐工具：
                      {skill.missing_tools.join("、")}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div>
            <p className="mb-2 text-sm font-medium">
              学生配置 Prompt
            </p>

            <pre className="max-h-96 overflow-auto
                            whitespace-pre-wrap break-all
                            rounded-lg bg-gray-950
                            p-4 text-xs leading-relaxed
                            text-green-400">
              {preview.prompt_preview}
            </pre>
          </div>
        </div>
      )}
    </section>
  );
}