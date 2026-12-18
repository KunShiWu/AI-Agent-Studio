import type {
    ToolCallRecord,
  } from "@/lib/agent-types";
  
  interface Props {
    record: ToolCallRecord;
    displayName: string;
    running: boolean;
    showDetails?: boolean;
  }
  
  export default function ToolCallCard({
    record,
    displayName,
    running,
    showDetails = true,
  }: Props) {
    const statusText = {
      pending: running ? "等待工具结果" : "执行结果未确认",
      success: "执行成功",
      error: "执行失败",
      not_executed: "未执行",
    }[record.status];
  
    const statusColor = {
      pending: "bg-amber-50 text-amber-700",
      success: "bg-green-50 text-green-700",
      error: "bg-red-50 text-red-700",
      not_executed: "bg-slate-100 text-slate-500",
    }[record.status];
  
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-4">
        <div className="flex items-center justify-between gap-2">
          <div>
            <p className="font-medium text-slate-800">
              🔧 {displayName}
            </p>
  
            <p className="mt-1 text-xs text-slate-500">
              {record.name}
            </p>
          </div>
  
          <span
            className={`rounded-full px-3 py-1 text-xs ${statusColor}`}
          >
            {statusText}
          </span>
        </div>
        {showDetails && (
            <details className="mt-3">
            <summary className="cursor-pointer text-sm text-slate-600">
            查看工具调用详情
            </summary>

            <div className="mt-3 space-y-3">
            <div>
                <p className="mb-1 text-xs text-slate-500">
                调用编号
                </p>

                <p className="break-all text-xs text-slate-600">
                {record.call_id}
                </p>
            </div>

            <div>
                <p className="mb-1 text-xs text-slate-500">
                输入参数
                </p>

                <pre className="whitespace-pre-wrap break-all
                                rounded-lg bg-slate-50 p-3
                                text-xs text-slate-700">
                {JSON.stringify(record.arguments, null, 2)}
                </pre>
            </div>

            {record.result !== null && (
                <div>
                <p className="mb-1 text-xs text-slate-500">
                    执行结果
                </p>

                <pre className="max-h-64 overflow-auto
                                whitespace-pre-wrap break-all
                                rounded-lg bg-slate-50 p-3
                                text-xs text-slate-700">
                    {record.result}
                </pre>
                </div>
            )}
            </div>
            </details>
        )}
       
      </div>
    );
  }