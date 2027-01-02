import type { WorkflowInstance } from "../hooks/useDashboardData";
import { NODE_STATE_META } from "../hooks/useDashboardData";

interface Props {
  workflows: WorkflowInstance[];
}

export function Timeline({ workflows }: Props) {
  const sorted = [...workflows].sort((a, b) => b.createdAt - a.createdAt);

  if (sorted.length === 0) {
    return <div className="flex h-full items-center justify-center text-slate-500">暂无执行记录</div>;
  }

  return (
    <div className="h-full overflow-y-auto bg-[linear-gradient(180deg,_rgba(2,6,23,0.94)_0%,_rgba(15,23,42,0.96)_100%)] p-6">
      <div className="mx-auto max-w-6xl">
        <h2 className="text-lg font-semibold text-slate-50">执行记录</h2>
        <div className="mt-4 space-y-4">
          {sorted.map((workflow) => (
            <article
              key={workflow.id}
              className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/20"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="font-medium text-slate-100">{workflow.name}</div>
                  <div className="mt-1 font-mono text-xs text-slate-500">{workflow.id}</div>
                </div>
                <span className={`rounded-full border px-3 py-1 text-xs ${stateClass(workflow.state)}`}>
                  {workflow.state}
                </span>
              </div>

              <div className="mt-4 grid gap-2 md:grid-cols-5">
                {workflow.nodes.map((node) => {
                  const meta = NODE_STATE_META[node.state];
                  return (
                    <div
                      key={node.id}
                      className="rounded-2xl border border-slate-800 bg-slate-950 p-3 shadow-sm"
                    >
                      <div className="truncate text-xs text-slate-400">{node.id}</div>
                      <div className="mt-1 text-sm text-slate-100">{node.state}</div>
                      <div className="mt-2 h-1.5 rounded-full bg-slate-800">
                        <div
                          className="h-1.5 rounded-full"
                          style={{ backgroundColor: meta.color, width: progressWidth(node.state) }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}

function stateClass(state: string) {
  switch (state) {
    case "completed":
      return "border-emerald-400/70 bg-emerald-500/15 text-emerald-100";
    case "failed":
      return "border-rose-400/70 bg-rose-500/15 text-rose-100";
    case "waiting_approval":
      return "border-violet-400/70 bg-violet-500/15 text-violet-100";
    default:
      return "border-amber-400/70 bg-amber-500/15 text-amber-100";
  }
}

function progressWidth(state: string) {
  switch (state) {
    case "completed":
      return "100%";
    case "running":
    case "waiting_approval":
      return "68%";
    case "failed":
      return "34%";
    default:
      return "18%";
  }
}
