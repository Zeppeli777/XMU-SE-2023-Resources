import { useState } from "react";
import type { ApprovalInfo } from "../hooks/useDashboardData";

interface Props {
  approvals: ApprovalInfo[];
  onResolve: (id: string, action: "approve" | "reject") => Promise<void>;
}

export function ApprovalPanel({ approvals, onResolve }: Props) {
  const [processing, setProcessing] = useState<string | null>(null);
  const pending = approvals.filter((approval) => approval.status === "pending");
  const history = approvals.filter((approval) => approval.status !== "pending");

  async function resolve(id: string, action: "approve" | "reject") {
    setProcessing(id);
    try {
      await onResolve(id, action);
    } catch (err) {
      alert(err instanceof Error ? err.message : "审批操作失败");
    } finally {
      setProcessing(null);
    }
  }

  return (
    <div className="h-full bg-[linear-gradient(180deg,_rgba(15,23,42,0.95)_0%,_rgba(2,6,23,0.98)_100%)] p-4">
      <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-5 shadow-xl shadow-slate-950/25">
        <h2 className="text-lg font-semibold text-slate-50">人工审批</h2>
        <p className="mt-2 text-sm leading-6 text-slate-400">
          工作流在审批节点暂停。通过后会继续归档，拒绝则该流程标记为失败。
        </p>

        <div className="mt-4 grid grid-cols-2 gap-3">
          <SummaryCard label="待处理" value={pending.length} tone="violet" />
          <SummaryCard label="历史记录" value={history.length} tone="slate" />
        </div>
      </div>

      <div className="mt-4 space-y-4">
        {pending.length === 0 ? (
          <div className="rounded-3xl border border-slate-800 bg-slate-950/80 p-6 text-center text-sm text-slate-500">
            暂无待审批项
          </div>
        ) : (
          pending.map((approval) => (
            <div key={approval.id} className="rounded-3xl border border-violet-700/70 bg-slate-950/90 p-4 shadow-xl shadow-violet-950/10">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="font-mono text-xs text-violet-300">{approval.id}</div>
                  <div className="mt-2 text-sm font-medium text-slate-100">{approval.message}</div>
                </div>
                <span className="rounded-full border border-violet-500/60 bg-violet-500/15 px-2.5 py-1 text-[11px] text-violet-100">
                  pending
                </span>
              </div>

              <dl className="mt-4 grid gap-2 text-xs text-slate-400">
                <MetaRow label="workflow" value={approval.workflowId} />
                <MetaRow label="node" value={approval.nodeId} />
              </dl>

              <div className="mt-4 grid grid-cols-2 gap-2">
                <button
                  disabled={processing === approval.id}
                  onClick={() => resolve(approval.id, "approve")}
                  className="rounded-2xl bg-emerald-600 px-3 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-500 disabled:opacity-60"
                >
                  {processing === approval.id ? "处理中..." : "通过并继续"}
                </button>
                <button
                  disabled={processing === approval.id}
                  onClick={() => resolve(approval.id, "reject")}
                  className="rounded-2xl bg-rose-700 px-3 py-2.5 text-sm font-medium text-white transition hover:bg-rose-600 disabled:opacity-60"
                >
                  {processing === approval.id ? "处理中..." : "拒绝并终止"}
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {history.length > 0 && (
        <div className="mt-4 rounded-3xl border border-slate-800 bg-slate-900/70 p-4 shadow-xl shadow-slate-950/20">
          <h3 className="text-sm font-medium text-slate-200">历史审批</h3>
          <div className="mt-3 space-y-2">
            {history.map((approval) => (
              <div
                key={approval.id}
                className="rounded-2xl border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-300"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate font-mono">{approval.id}</span>
                  <span
                    className={
                      approval.status === "approved" ? "text-emerald-300" : "text-rose-300"
                    }
                  >
                    {approval.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function SummaryCard({
  label,
  tone,
  value,
}: {
  label: string;
  tone: "violet" | "slate";
  value: number;
}) {
  const style =
    tone === "violet"
      ? "border-violet-700/70 bg-violet-950/20 text-violet-100"
      : "border-slate-700 bg-slate-950 text-slate-100";

  return (
    <div className={`rounded-2xl border px-3 py-3 ${style}`}>
      <div className="text-xs opacity-80">{label}</div>
      <div className="mt-1 font-mono text-lg">{value}</div>
    </div>
  );
}

function MetaRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-900/70 px-3 py-2">
      <dt>{label}</dt>
      <dd className="max-w-[190px] truncate font-mono text-slate-300">{value}</dd>
    </div>
  );
}
