import { useEffect, useState } from "react";
import type {
  ReportPayload,
  ServiceStatus,
  WorkflowInstance,
} from "../hooks/useDashboardData";
import { getWorkflowSummary } from "../hooks/useDashboardData";

interface Props {
  services: ServiceStatus[];
  workflow?: WorkflowInstance;
  getReport: (workflowId: string) => Promise<ReportPayload>;
}

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:19300";

export function ServicePanel({ services, workflow, getReport }: Props) {
  const [report, setReport] = useState<ReportPayload>({ content: "" });
  const summary = getWorkflowSummary(workflow);
  const service = workflow?.context?.service as
    | { id?: string; service?: string; host?: string; port?: number }
    | undefined;
  const kvAddr = workflow?.context?.kvAddr as string | undefined;
  const transcript = (workflow?.context?.reactTranscript as string[] | undefined) ?? [];
  const memoryProfile = workflow?.context?.memoryProfile as
    | { style?: string; archive?: string }
    | undefined;
  const waitingApproval = workflow?.state === "waiting_approval";
  const reportRefreshKey = workflow
    ? JSON.stringify({
        id: workflow.id,
        state: workflow.state,
        nodes: workflow.nodes.map((node) => ({ id: node.id, state: node.state })),
        reportDraft: workflow.context?.reportDraft,
        reportMarkdownPath: workflow.context?.reportMarkdownPath,
        reportDocxPath: workflow.context?.reportDocxPath,
        plan: workflow.context?.plan,
        reviewStatus: workflow.context?.reviewStatus,
      })
    : "";

  useEffect(() => {
    if (!workflow?.id) {
      setReport({ content: "" });
      return;
    }

    getReport(workflow.id)
      .then((result) => setReport(result))
      .catch(() => setReport({ content: "" }));
  }, [workflow?.id, reportRefreshKey, getReport]);

  const reportReady = Boolean(report.docxPath || report.markdownPath || report.content);

  return (
    <div className="h-full overflow-y-auto bg-[linear-gradient(180deg,_rgba(2,6,23,0.94)_0%,_rgba(15,23,42,0.96)_100%)] p-6">
      <div className="mx-auto max-w-6xl space-y-6">
        <section className="grid gap-4 lg:grid-cols-3">
          <InfoCard title="当前流程状态" value={workflow?.state ?? "未启动"}>
            {waitingApproval
              ? "主流程已经停在人工审批，说明执行与报告阶段已经完成。"
              : "这里用来观察工作流是否正在执行、等待确认或已经完成。"}
          </InfoCard>
          <InfoCard title="工作区目录" value={summary.workspacePath}>
            上传文件、报告草稿与运行产物会统一落在该目录下的 `.workflow-runtime` 中。
          </InfoCard>
          <InfoCard
            title="KV 集成"
            value={services.find((item) => item.name === "kv-store")?.online ? "online" : "offline"}
          >
            KV 不是主流程的强依赖，只在需要中间件能力演示或状态外存时接入。
          </InfoCard>
        </section>

        <section className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
          <h2 className="text-lg font-semibold text-slate-50">作业来源与上下文</h2>
          <div className="mt-4 grid gap-3 text-sm md:grid-cols-2 xl:grid-cols-3">
            <ContextRow label="来源类型" value={summary.sourceType} />
            <ContextRow label="来源位置" value={summary.sourceLocation} />
            <ContextRow label="工作区" value={summary.workspacePath} />
            <ContextRow label="KV 地址" value={kvAddr ?? "-"} />
            <ContextRow label="服务名" value={service?.service ?? "-"} />
            <ContextRow label="主机端口" value={service ? `${service.host}:${service.port}` : "-"} />
          </div>
          <div className="mt-4 rounded-2xl border border-slate-800 bg-slate-950 p-4 text-sm leading-6 text-slate-300">
            {summary.requirement || "启动流程后，这里会显示解析后的作业要求。"}
          </div>
        </section>

        <section className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-semibold text-slate-50">报告产物</h2>
              <p className="mt-1 text-sm text-slate-400">展示真实生成的草稿和可下载文件。</p>
            </div>
            {workflow?.id && (
              <div className="flex flex-wrap gap-2">
                <DownloadLink href={`${API_BASE}/api/workflows/${workflow.id}/report.txt`} label="下载 TXT" />
                <DownloadLink href={`${API_BASE}/api/workflows/${workflow.id}/report.md`} label="下载 MD" />
                <DownloadLink href={`${API_BASE}/api/workflows/${workflow.id}/report.docx`} label="下载 DOCX" />
              </div>
            )}
          </div>

          {reportReady && (
            <div className="mt-4 rounded-2xl border border-emerald-800 bg-emerald-950/60 px-4 py-3 text-sm text-emerald-200">
              {waitingApproval ? "报告已经生成并落盘，等待你确认后继续归档。" : "报告文件已经生成，可直接打开或下载。"}
            </div>
          )}

          <div className="mt-4 grid gap-3 text-sm md:grid-cols-3">
            <ContextRow label="Markdown" value={report.markdownPath ?? "-"} />
            <ContextRow label="DOCX" value={report.docxPath ?? "-"} />
            <ContextRow label="产物目录" value={report.directory ?? "-"} />
          </div>

          <div className="mt-4 grid gap-3 text-sm md:grid-cols-2 xl:grid-cols-4">
            <ContextRow label="需求分析" value={report.analysisPath ?? "-"} />
            <ContextRow label="调研材料" value={report.researchPath ?? "-"} />
            <ContextRow label="作业解答 / 实现" value={report.solutionPath ?? "-"} />
            <ContextRow label="风格画像" value={report.styleProfilePath ?? "-"} />
          </div>

          {report.agentRuns && report.agentRuns.length > 0 && (
            <div className="mt-4 rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <div className="text-xs text-slate-500">Agent 协作记录</div>
              <div className="mt-3 grid gap-2 md:grid-cols-2 xl:grid-cols-3">
                {report.agentRuns.map((run, index) => (
                  <div key={`${run.agent}-${index}`} className="rounded-xl border border-slate-800 bg-slate-900 px-3 py-2">
                    <div className="text-sm font-medium text-cyan-200">{run.agent}</div>
                    <div className="mt-1 text-xs text-slate-400">{run.status} · {run.mode ?? "deterministic"} · {run.artifact}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="mt-4 grid gap-4 xl:grid-cols-2">
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <div className="text-xs text-slate-500">识别到的作业要求</div>
              <div className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-200">
                {report.assignmentRequirement || summary.requirement || "暂无"}
              </div>
            </div>
            <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4">
              <div className="text-xs text-slate-500">执行计划</div>
              <div className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-200">
                {report.planItems && report.planItems.length > 0
                  ? report.planItems.map((item, index) => `${index + 1}. ${item}`).join("\n")
                  : "暂无"}
              </div>
            </div>
          </div>

          <pre className="mt-4 max-h-96 overflow-auto whitespace-pre-wrap rounded-2xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-300">
            {report.content || "流程执行到报告节点后，这里会显示真实报告草稿。"}
          </pre>

          {report.solutionDraft && (
            <div className="mt-4">
              <div className="mb-2 text-xs text-slate-500">执行 Agent 核心产物</div>
              <pre className="max-h-80 overflow-auto whitespace-pre-wrap rounded-2xl border border-cyan-900 bg-slate-950 p-4 text-sm text-slate-300">
                {report.solutionDraft}
              </pre>
            </div>
          )}

          {report.generatedArtifacts && report.generatedArtifacts.length > 0 && (
            <div className="mt-4 rounded-2xl border border-emerald-900 bg-slate-950 p-4">
              <div className="text-xs text-slate-500">执行 Agent 生成的文件</div>
              <div className="mt-2 space-y-1 font-mono text-xs text-emerald-200">
                {report.generatedArtifacts.map((path) => <div key={path}>{path}</div>)}
              </div>
            </div>
          )}
        </section>

        <section className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
            <h2 className="text-lg font-semibold text-slate-50">执行摘要</h2>
            <div className="mt-4 grid gap-3 text-sm md:grid-cols-2">
              <ContextRow label="写入 key" value={(workflow?.context?.setKey as string) ?? "-"} />
              <ContextRow label="写入 value" value={(workflow?.context?.setValue as string) ?? "-"} />
              <ContextRow label="校验值" value={(workflow?.context?.getValue as string) ?? "-"} />
              <ContextRow label="审核状态" value={(workflow?.context?.reviewStatus as string) ?? "-"} />
            </div>
            <div className="mt-4 rounded-2xl border border-slate-800 bg-slate-950 p-4 text-sm leading-6 text-slate-300">
              {summary.runtimeSummary}
            </div>
          </div>

          <div className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
            <h2 className="text-lg font-semibold text-slate-50">归档与风格沉淀</h2>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              <ContextRow label="风格标签" value={memoryProfile?.style ?? "-"} />
              <ContextRow label="归档类型" value={memoryProfile?.archive ?? "-"} />
            </div>
            <div className="mt-4 grid gap-3 text-sm md:grid-cols-2">
              <ContextRow label="assignment.json" value={report.assignmentSnapshotPath ?? "-"} />
              <ContextRow label="plan.json" value={report.planPath ?? "-"} />
              <ContextRow label="review.json" value={report.reviewPath ?? "-"} />
              <ContextRow label="archive.json" value={report.archivePath ?? "-"} />
            </div>
          </div>
        </section>

        <section className="grid gap-6 xl:grid-cols-[1.05fr_0.95fr]">
          <div className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
            <h2 className="text-lg font-semibold text-slate-50">ReAct 轨迹</h2>
            <div className="mt-4 space-y-2">
              {transcript.length === 0 ? (
                <div className="rounded-2xl border border-slate-800 bg-slate-950 p-4 text-sm text-slate-400">
                  启动流程后，这里会显示 thought / action / observation 轨迹。
                </div>
              ) : (
                transcript.map((entry, index) => (
                  <div
                    key={`${index}-${entry}`}
                    className="rounded-2xl border border-slate-800 bg-slate-950 px-3 py-2 font-mono text-xs text-slate-300"
                  >
                    {entry}
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
            <h2 className="text-lg font-semibold text-slate-50">服务发现结果</h2>
            <div className="mt-4 space-y-3">
              {services.map((item) => (
                <div key={item.name} className="rounded-2xl border border-slate-800 bg-slate-950 p-4 text-sm">
                  <div className="flex items-center justify-between gap-4">
                    <span className="font-medium text-slate-100">{item.name}</span>
                    <span className={item.online ? "text-emerald-300" : "text-rose-300"}>
                      {item.online ? "online" : "offline"}
                    </span>
                  </div>
                  <div className="mt-2 font-mono text-xs text-slate-400">
                    {item.instance ? `${item.instance.id} ${item.instance.host}:${item.instance.port}` : item.error}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

function DownloadLink({ href, label }: { href: string; label: string }) {
  return (
    <a
      href={href}
      className="rounded-full border border-cyan-500 bg-cyan-950 px-3 py-2 text-xs text-cyan-200 transition hover:bg-cyan-900"
      target="_blank"
      rel="noreferrer"
    >
      {label}
    </a>
  );
}

function InfoCard({
  children,
  title,
  value,
}: {
  children: React.ReactNode;
  title: string;
  value: string;
}) {
  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-900/85 p-5 shadow-xl shadow-slate-950/25">
      <div className="text-sm text-slate-400">{title}</div>
      <div className="mt-2 truncate font-mono text-lg text-slate-100">{value}</div>
      <p className="mt-3 text-sm leading-6 text-slate-400">{children}</p>
    </div>
  );
}

function ContextRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-950 px-3 py-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className="mt-1 break-all font-mono text-sm text-slate-200">{value}</div>
    </div>
  );
}
