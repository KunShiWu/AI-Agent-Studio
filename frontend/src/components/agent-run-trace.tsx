import type { RunTraceItem } from "@/lib/agent-trace";

interface Props {
  items: RunTraceItem[];
  running: boolean;
}

const DOT_COLOR = {
  info: "bg-blue-500",
  success: "bg-emerald-500",
  error: "bg-red-500",
  stopped: "bg-slate-500",
};

const TONE_LABEL = {
  info: "事件",
  success: "完成",
  error: "异常",
  stopped: "停止",
};

export default function AgentRunTrace({
  items,
  running,
}: Props) {

  if (items.length === 0) {
    return null;
  }

  return (
    <section className="rounded-xl border border-violet-200
                        bg-violet-50/50 p-4">

      <div className="flex flex-wrap items-center
                      justify-between gap-2">

        <h3 className="text-sm font-semibold text-violet-800">
          智能体运行过程
        </h3>

        <span className="text-xs text-slate-500">
          {running ? "正在运行" : "本次运行记录"}
        </span>

      </div>

      <ol className="mt-4 space-y-4 border-l-2
                     border-violet-200 pl-4">

        {items.map((item, index) => (

          <li key={index} className="relative min-w-0">

            <span
              aria-hidden="true"
              className={`absolute -left-[21px] top-1
                          h-2.5 w-2.5 rounded-full
                          ${DOT_COLOR[item.tone]}`}
            />

            <p className="break-words text-sm
                          font-medium text-slate-800">

              {item.title}

              <span className="ml-2 text-xs
                               font-normal text-slate-500">
                {TONE_LABEL[item.tone]}
              </span>

            </p>

            {item.detail && (
              <p className="mt-1 break-words text-xs
                            leading-5 text-slate-600">
                {item.detail}
              </p>
            )}

          </li>

        ))}

      </ol>

      {running && (
        <p className="mt-4 text-xs text-violet-700">
          正在等待后续运行事件……
        </p>
      )}

    </section>
  );
}