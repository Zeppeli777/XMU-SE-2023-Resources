import { useEffect, useMemo, useState } from "react";
import { ApprovalPanel } from "./components/ApprovalModal";
import { DagView } from "./components/DagView";
import { ServicePanel } from "./components/AgentCard";
import { Timeline } from "./components/Timeline";
import { getNodeProgress, useDashboardData } from "./hooks/useDashboardData";
import type {
  BrowseResult,
  RuntimeConfigPayload,
  RuntimeStatus,
  StartWorkflowRequest,
  UploadedAssignment,
  WorkspaceInfo,
} from "./hooks/useDashboardData";

type Tab = "workflow" | "services" | "timeline";
type SourceMode = "text" | "file" | "web";
type ToolPanel = "assignment" | "settings" | null;

const DEFAULT_FORM: StartWorkflowRequest = {
  name: "middleware-assignment-run",
  courseType: "middleware",
  source: "source: inline",
  requirement: "",
  skills: ["doc-report", "code-generation", "paper-search"],
  workspacePath: "",
};

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>("workflow");
  const [toolPanel, setToolPanel] = useState<ToolPanel>(null);
  const [approvalOpen, setApprovalOpen] = useState(false);
  const [launching, setLaunching] = useState(false);
  const [notice, setNotice] = useState<{ tone: "success" | "danger"; text: string } | null>(null);
  const {
    approvals,
    browseFS,
    error,
    getReport,
    latestWorkflow,
    loading,
    previewAssignmentFile,
    resolveApproval,
    runtime,
    saveRuntimeConfig,
    services,
    startWorkflow,
    uploadAssignment,
    workflows,
    workspaces,
  } = useDashboardData();

  const [assignmentForm, setAssignmentForm] = useState<StartWorkflowRequest>(DEFAULT_FORM);
  const [uploaded, setUploaded] = useState<UploadedAssignment | null>(null);
  const [sourceMode, setSourceMode] = useState<SourceMode>("text");

  const runningCount = useMemo(
    () => workflows.filter((item) => ["running", "waiting_approval"].includes(item.state)).length,
    [workflows]
  );

  const progress = useMemo(() => getNodeProgress(latestWorkflow), [latestWorkflow]);
  const pendingCount = approvals.filter((item) => item.status === "pending").length;

  useEffect(() => {
    if (!assignmentForm.workspacePath && workspaces.length > 0) {
      const preferred = workspaces.find((item) => item.name === "final-project") ?? workspaces[0];
      setAssignmentForm((prev) => ({ ...prev, workspacePath: preferred.path }));
    }
  }, [assignmentForm.workspacePath, workspaces]);

  const reportDocxPath =
    typeof latestWorkflow?.context?.reportDocxPath === "string"
      ? latestWorkflow.context.reportDocxPath
      : "";

  async function launchWorkflow(payload?: StartWorkflowRequest) {
    setLaunching(true);
    setNotice(null);
    try {
      await startWorkflow(payload);
      setNotice({ tone: "success", text: payload ? "自定义作业已提交，工作流开始执行。" : "默认工作流已启动。" });
      setToolPanel(null);
      setActiveTab("workflow");
    } catch (err) {
      setNotice({ tone: "danger", text: err instanceof Error ? err.message : "启动工作流失败" });
    } finally {
      setLaunching(false);
    }
  }

  return (
    <div className="flex h-screen flex-col overflow-hidden bg-slate-950 text-slate-100">
      <header className="relative z-30 shrink-0 border-b border-slate-800/80 bg-slate-950/90 px-4 py-3 backdrop-blur-xl sm:px-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-3">
            <div className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl border border-cyan-400/25 bg-cyan-400/10 text-lg text-cyan-200 shadow-lg shadow-cyan-950/30">
              ◇
            </div>
            <div className="min-w-0">
              <div className="text-[10px] uppercase tracking-[0.26em] text-cyan-300/70">Agent Harness</div>
              <h1 className="truncate text-base font-semibold tracking-tight sm:text-lg">多 Agent 作业编排中间件</h1>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-end gap-2">
            <StatusBadge label="工作流" value={workflows.length} />
            <StatusBadge label="运行中" value={runningCount} tone={runningCount > 0 ? "active" : "default"} />
            <button
              type="button"
              onClick={() => setApprovalOpen((current) => !current)}
              className={`relative rounded-xl border px-3 py-2 text-xs font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-violet-400 xl:hidden ${
                pendingCount > 0
                  ? "border-violet-400/50 bg-violet-500/15 text-violet-100 hover:bg-violet-500/25"
                  : "border-slate-700/80 bg-slate-900/80 text-slate-300 hover:border-slate-600 hover:text-white"
              }`}
              aria-expanded={approvalOpen}
            >
              审批 {pendingCount > 0 && <span className="ml-1 text-violet-300">{pendingCount}</span>}
            </button>
            <button
              type="button"
              onClick={() => setToolPanel((current) => (current === "settings" ? null : "settings"))}
              className={`rounded-xl border px-3 py-2 text-xs font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                toolPanel === "settings"
                  ? "border-cyan-400/50 bg-cyan-500/15 text-cyan-100"
                  : "border-slate-700/80 bg-slate-900/80 text-slate-300 hover:border-slate-600 hover:text-white"
              }`}
              aria-expanded={toolPanel === "settings"}
            >
              模型设置
            </button>
            <button
              type="button"
              onClick={() => setToolPanel((current) => (current === "assignment" ? null : "assignment"))}
              className="rounded-xl border border-cyan-400/50 bg-cyan-500 px-3.5 py-2 text-xs font-semibold text-slate-950 shadow-lg shadow-cyan-950/30 transition hover:bg-cyan-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-200"
              aria-expanded={toolPanel === "assignment"}
            >
              ＋ 新建作业
            </button>
          </div>
        </div>

        <div className="mt-3 flex min-w-0 items-center gap-2 overflow-x-auto pb-0.5 text-xs">
          <span className={`inline-flex shrink-0 items-center gap-2 rounded-full border px-3 py-1.5 ${error ? "border-rose-800/80 bg-rose-950/50 text-rose-200" : "border-emerald-800/70 bg-emerald-950/40 text-emerald-200"}`}>
            <span className={`h-1.5 w-1.5 rounded-full ${error ? "bg-rose-400" : "bg-emerald-400"}`} />
            {error ? "后端离线" : "系统在线"}
          </span>
          <RuntimeChip label={`${runtime?.llm.provider ?? "mock"} / ${runtime?.llm.model ?? "mock-agent"}`} />
          <RuntimeChip label={`进度 ${progress.completed}/${progress.total || 0}`} />
          <RuntimeChip label={`KV ${runtime?.kvEnabled ? "已启用" : "未启用"}`} />
          {reportDocxPath && <RuntimeChip label="DOCX 已生成" tone="success" />}
          {error && <span className="hidden truncate text-rose-300/70 sm:inline" title={error}>{error}</span>}
        </div>
      </header>

      {toolPanel && (
        <section className="relative z-20 max-h-[48vh] shrink-0 overflow-y-auto border-b border-slate-800 bg-slate-950 shadow-2xl shadow-black/25">
          <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-800/80 bg-slate-950/95 px-4 py-2.5 backdrop-blur sm:px-6">
            <div>
              <div className="text-sm font-medium text-slate-100">{toolPanel === "assignment" ? "创建新的作业工作流" : "模型与运行时设置"}</div>
              <div className="mt-0.5 text-xs text-slate-500">{toolPanel === "assignment" ? "选择来源、工作目录与所需能力" : "低频配置按需展开，保存后自动收起即可"}</div>
            </div>
            <button type="button" onClick={() => setToolPanel(null)} className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-300 transition hover:text-white">收起</button>
          </div>
          {toolPanel === "settings" ? (
            <LlmConfigPanel runtime={runtime} onSave={saveRuntimeConfig} />
          ) : (
            <AssignmentLauncher
              browseFS={browseFS}
              form={assignmentForm}
              onSubmit={() => launchWorkflow(assignmentForm)}
              onUpload={uploadAssignment}
              previewAssignmentFile={previewAssignmentFile}
              setForm={setAssignmentForm}
              setSourceMode={setSourceMode}
              setUploaded={setUploaded}
              sourceMode={sourceMode}
              uploaded={uploaded}
              workspaces={workspaces}
            />
          )}
        </section>
      )}

      <div className="flex min-h-0 flex-1">
        <main className="flex min-w-0 flex-1 flex-col">
          <nav className="flex shrink-0 items-center justify-between gap-3 border-b border-slate-800 bg-slate-900/75 px-3 py-2 backdrop-blur sm:px-4">
            <div className="flex gap-1 overflow-x-auto" role="tablist" aria-label="控制台视图">
              <TabButton active={activeTab === "workflow"} onClick={() => setActiveTab("workflow")}>工作流</TabButton>
              <TabButton active={activeTab === "services"} onClick={() => setActiveTab("services")}>产物与服务</TabButton>
              <TabButton active={activeTab === "timeline"} onClick={() => setActiveTab("timeline")}>执行记录</TabButton>
            </div>
            <button
              type="button"
              onClick={() => launchWorkflow()}
              disabled={launching}
              className="hidden shrink-0 rounded-xl border border-emerald-400/40 bg-emerald-500/15 px-3 py-1.5 text-xs font-medium text-emerald-200 transition hover:bg-emerald-500/25 disabled:cursor-wait disabled:opacity-60 sm:block"
            >
              {launching ? "正在启动…" : "快速启动默认流程"}
            </button>
          </nav>

          <div className="min-h-0 flex-1 overflow-hidden">
            {activeTab === "workflow" && <DagView loading={loading} workflow={latestWorkflow} />}
            {activeTab === "services" && <ServicePanel getReport={getReport} services={services} workflow={latestWorkflow} />}
            {activeTab === "timeline" && <Timeline workflows={workflows} />}
          </div>
        </main>

        {approvalOpen && <button type="button" aria-label="关闭审批面板" onClick={() => setApprovalOpen(false)} className="fixed inset-0 z-40 bg-slate-950/65 backdrop-blur-sm xl:hidden" />}
        <aside className={`fixed inset-y-0 right-0 z-50 w-[min(92vw,380px)] overflow-y-auto border-l border-slate-800 bg-slate-950 shadow-2xl shadow-black/40 transition-transform duration-300 xl:static xl:z-auto xl:w-[360px] xl:translate-x-0 xl:shadow-none ${approvalOpen ? "translate-x-0" : "translate-x-full"}`}>
          <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-800 bg-slate-950/95 px-4 py-3 backdrop-blur xl:hidden">
            <span className="text-sm font-medium">审批中心</span>
            <button type="button" onClick={() => setApprovalOpen(false)} className="rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300">关闭</button>
          </div>
          <ApprovalPanel approvals={approvals} onResolve={resolveApproval} />
        </aside>
      </div>

      {notice && (
        <button
          type="button"
          onClick={() => setNotice(null)}
          className={`fixed bottom-5 left-1/2 z-[70] max-w-[min(92vw,560px)] -translate-x-1/2 rounded-2xl border px-4 py-3 text-left text-sm shadow-2xl backdrop-blur ${notice.tone === "success" ? "border-emerald-500/40 bg-emerald-950/95 text-emerald-100" : "border-rose-500/40 bg-rose-950/95 text-rose-100"}`}
        >
          {notice.text}<span className="ml-3 text-xs opacity-60">点击关闭</span>
        </button>
      )}
    </div>
  );
}

function LlmConfigPanel({
  runtime,
  onSave,
}: {
  runtime: RuntimeStatus | null;
  onSave: (payload: RuntimeConfigPayload) => Promise<RuntimeStatus["llm"]>;
}) {
  const [provider, setProvider] = useState("mock");
  const [baseUrl, setBaseUrl] = useState("");
  const [model, setModel] = useState("mock-agent");
  const [apiKey, setApiKey] = useState("");
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    setProvider(runtime?.llm.provider ?? "mock");
    setBaseUrl(runtime?.llm.baseUrl ?? "");
    setModel(runtime?.llm.model ?? "mock-agent");
  }, [runtime?.llm.baseUrl, runtime?.llm.model, runtime?.llm.provider]);

  async function submit() {
    setSaving(true);
    setMessage(null);
    try {
      const saved = await onSave({
        provider,
        baseUrl,
        model,
        apiKey: apiKey.trim(),
      });
      setApiKey("");
      setMessage(
        `已保存到 ${saved.configPath ?? "配置文件"}，当前为 ${saved.provider} / ${saved.model}${saved.apiKeyConfigured ? "，Key 已配置" : ""}`
      );
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "保存失败");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="border-b border-slate-800 bg-slate-950/90 px-4 py-3">
      <div className="grid gap-3 xl:grid-cols-[1fr_1.4fr_1fr_1.2fr_auto]">
        <label className="text-xs text-slate-400">
          LLM Provider
          <select
            value={provider}
            onChange={(event) => setProvider(event.target.value)}
            className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
          >
            <option value="mock">mock</option>
            <option value="moonshot">moonshot</option>
            <option value="minimax">minimax</option>
            <option value="openai-compatible">openai-compatible</option>
          </select>
        </label>

        <label className="text-xs text-slate-400">
          Base URL
          <input
            value={baseUrl}
            onChange={(event) => setBaseUrl(event.target.value)}
            className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
            placeholder="mock 可留空，兼容 OpenAI 时填写接口根地址"
          />
        </label>

        <label className="text-xs text-slate-400">
          Model
          <input
            value={model}
            onChange={(event) => setModel(event.target.value)}
            className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
          />
        </label>

        <label className="text-xs text-slate-400">
          API Key
          <input
            type="password"
            value={apiKey}
            onChange={(event) => setApiKey(event.target.value)}
            className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
            placeholder={runtime?.llm.apiKeyConfigured ? "留空则保留现有 Key" : "输入新的 API Key"}
          />
        </label>

        <div className="flex items-end">
          <button
            onClick={() => submit().catch((err) => alert(err.message))}
            disabled={saving}
            className="w-full rounded-2xl border border-amber-500 bg-amber-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-amber-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {saving ? "保存中..." : "保存 LLM 配置"}
          </button>
        </div>
      </div>

      <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
        <span>配置文件：{runtime?.llm.configPath ?? "未启用"}</span>
        <span>当前 Key 状态：{runtime?.llm.apiKeyConfigured ? "已配置" : "未配置"}</span>
        {message && <span className="text-cyan-300">{message}</span>}
      </div>
    </section>
  );
}

function AssignmentLauncher({
  browseFS,
  form,
  onSubmit,
  onUpload,
  previewAssignmentFile,
  setForm,
  setSourceMode,
  setUploaded,
  sourceMode,
  uploaded,
  workspaces,
}: {
  browseFS: (path?: string) => Promise<BrowseResult>;
  form: StartWorkflowRequest;
  onSubmit: () => Promise<void>;
  onUpload: (file: File, workspacePath?: string) => Promise<UploadedAssignment>;
  previewAssignmentFile: (path: string) => Promise<UploadedAssignment>;
  setForm: React.Dispatch<React.SetStateAction<StartWorkflowRequest>>;
  setSourceMode: React.Dispatch<React.SetStateAction<SourceMode>>;
  setUploaded: React.Dispatch<React.SetStateAction<UploadedAssignment | null>>;
  sourceMode: SourceMode;
  uploaded: UploadedAssignment | null;
  workspaces: WorkspaceInfo[];
}) {
  const skillOptions = [
    ["doc-report", "DOC 报告"],
    ["code-generation", "代码生成"],
    ["paper-search", "文献检索"],
    ["style-memory", "风格记忆"],
  ] as const;

  const [browserOpen, setBrowserOpen] = useState(false);
  const [browserMode, setBrowserMode] = useState<"workspace" | "file">("workspace");
  const [browseResult, setBrowseResult] = useState<BrowseResult | null>(null);
  const [browseLoading, setBrowseLoading] = useState(false);

  async function openBrowser(mode: "workspace" | "file", path?: string) {
    setBrowserMode(mode);
    setBrowserOpen(true);
    setBrowseLoading(true);
    try {
      const result = await browseFS(path);
      setBrowseResult(result);
    } finally {
      setBrowseLoading(false);
    }
  }

  async function openExistingFile(path: string) {
    const result = await previewAssignmentFile(path);
    setUploaded(result);
    setSourceMode("file");
    setForm((prev) => ({
      ...prev,
      source: `source: file=${result.path}`,
      requirement: result.extractedText || prev.requirement,
      workspacePath: result.workspacePath ?? prev.workspacePath,
    }));
    setBrowserOpen(false);
  }

  function toggleSkill(skill: string) {
    setForm((prev) => ({
      ...prev,
      skills: prev.skills.includes(skill)
        ? prev.skills.filter((item) => item !== skill)
        : [...prev.skills, skill],
    }));
  }

  function updateSource(nextMode: SourceMode, value?: string) {
    setSourceMode(nextMode);
    setForm((prev) => ({
      ...prev,
      source:
        nextMode === "file"
          ? `source: file=${value ?? uploaded?.path ?? ""}`
          : nextMode === "web"
            ? `source: website=${value ?? "https://"}`
            : "source: inline",
    }));
  }

  return (
    <>
      <section className="border-b border-slate-800 bg-slate-950/90 px-4 py-4">
        <div className="grid gap-4 xl:grid-cols-[1.1fr_1fr_2.2fr_auto]">
          <label className="text-xs text-slate-400">
            任务名
            <input
              value={form.name}
              onChange={(event) => setForm((prev) => ({ ...prev, name: event.target.value }))}
              className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
            />
          </label>

          <div className="grid gap-3">
            <label className="text-xs text-slate-400">
              课程类型
              <select
                value={form.courseType}
                onChange={(event) => setForm((prev) => ({ ...prev, courseType: event.target.value }))}
                className="mt-1 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
              >
                <option value="middleware">中间件</option>
                <option value="paper">论文 / 文献</option>
                <option value="programming">编程作业</option>
                <option value="general">通用课程</option>
              </select>
            </label>

            <label className="text-xs text-slate-400">
              工作目录
              <div className="mt-1 flex gap-2">
                <input
                  value={form.workspacePath}
                  onChange={(event) => setForm((prev) => ({ ...prev, workspacePath: event.target.value }))}
                  className="w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
                  placeholder="选择或输入真实目录路径"
                />
                <button
                  onClick={() =>
                    openBrowser("workspace", form.workspacePath || undefined).catch((err) => alert(err.message))
                  }
                  className="rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-xs text-slate-200"
                >
                  浏览
                </button>
              </div>
              <div className="mt-1 text-[11px] text-slate-500">
                当前识别：{findWorkspaceName(workspaces, form.workspacePath)}
              </div>
            </label>
          </div>

          <div className="grid gap-3">
            <div className="flex flex-wrap gap-2">
              <ModeButton active={sourceMode === "text"} onClick={() => updateSource("text")}>
                直接粘贴
              </ModeButton>
              <ModeButton active={sourceMode === "file"} onClick={() => updateSource("file")}>
                本地文件
              </ModeButton>
              <ModeButton active={sourceMode === "web"} onClick={() => updateSource("web", "https://")}>
                网页来源
              </ModeButton>
            </div>

            <label className="text-xs text-slate-400">
              作业来源
              <div className="mt-1 flex gap-2">
                <input
                  value={form.source}
                  onChange={(event) => setForm((prev) => ({ ...prev, source: event.target.value }))}
                  className="w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
                  placeholder="例如 source: file=C:\path\assignment.docx"
                />
                {sourceMode === "file" && (
                  <button
                    onClick={() =>
                      openBrowser("file", form.workspacePath || undefined).catch((err) => alert(err.message))
                    }
                    className="rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-xs text-slate-200"
                  >
                    选文件
                  </button>
                )}
              </div>
            </label>

            {sourceMode === "file" && (
              <label className="text-xs text-slate-400">
                上传作业文件
                <input
                  type="file"
                  accept=".txt,.md,.doc,.docx,.pdf"
                  onChange={async (event) => {
                    const file = event.target.files?.[0];
                    if (!file) return;
                    const result = await onUpload(file, form.workspacePath);
                    setUploaded(result);
                    setForm((prev) => ({
                      ...prev,
                      source: `source: file=${result.path}`,
                      requirement: result.extractedText || prev.requirement,
                      workspacePath: result.workspacePath ?? prev.workspacePath,
                    }));
                  }}
                  className="mt-1 block w-full text-sm text-slate-300 file:mr-3 file:rounded-2xl file:border-0 file:bg-slate-800 file:px-3 file:py-2 file:text-slate-100"
                />
              </label>
            )}

            <label className="text-xs text-slate-400">
              作业要求
              <textarea
                value={form.requirement ?? ""}
                onChange={(event) => setForm((prev) => ({ ...prev, requirement: event.target.value }))}
                className="mt-1 min-h-24 w-full rounded-2xl border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100"
                placeholder="直接粘贴作业要求，或通过文件导入后自动回填提取内容。"
              />
            </label>

            {uploaded && (
              <div className="rounded-2xl border border-slate-800 bg-slate-900 p-3 text-xs text-slate-300">
                <div className="font-medium text-slate-100">{uploaded.fileName}</div>
                <div className="mt-1 font-mono text-slate-400">{uploaded.path}</div>
                <div className="mt-1 text-slate-400">
                  工作目录：{uploaded.workspaceName ?? findWorkspaceName(workspaces, uploaded.workspacePath)}
                </div>
                <div className="mt-2 whitespace-pre-wrap text-slate-300">{uploaded.preview}</div>
                {uploaded.warning && <div className="mt-2 text-amber-300">{uploaded.warning}</div>}
              </div>
            )}
          </div>

          <div className="flex flex-col justify-between gap-3">
            <button
              onClick={() => onSubmit().catch((err) => alert(err.message))}
              className="rounded-2xl border border-cyan-500 bg-cyan-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-cyan-500"
            >
              提交自定义作业
            </button>
            <div className="text-xs leading-6 text-slate-500">
              建议先选工作目录，再上传题目文件或粘贴作业要求。勾选技能会影响规划阶段的工具调用策略。
            </div>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          {skillOptions.map(([value, label]) => (
            <button
              key={value}
              onClick={() => toggleSkill(value)}
              className={`rounded-full border px-3 py-1.5 text-xs transition ${
                form.skills.includes(value)
                  ? "border-cyan-500 bg-cyan-950 text-cyan-200"
                  : "border-slate-700 bg-slate-900 text-slate-400 hover:border-slate-500 hover:text-slate-200"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </section>

      {browserOpen && (
        <PathBrowserModal
          browseLoading={browseLoading}
          mode={browserMode}
          result={browseResult}
          onBrowse={(path) => openBrowser(browserMode, path)}
          onClose={() => setBrowserOpen(false)}
          onPickDirectory={(path) => {
            setForm((prev) => ({ ...prev, workspacePath: path }));
            setBrowserOpen(false);
          }}
          onPickFile={openExistingFile}
        />
      )}
    </>
  );
}

function PathBrowserModal({
  browseLoading,
  mode,
  result,
  onBrowse,
  onClose,
  onPickDirectory,
  onPickFile,
}: {
  browseLoading: boolean;
  mode: "workspace" | "file";
  result: BrowseResult | null;
  onBrowse: (path?: string) => Promise<void>;
  onClose: () => void;
  onPickDirectory: (path: string) => void;
  onPickFile: (path: string) => Promise<void>;
}) {
  return (
    <div className="fixed inset-0 z-[80] flex items-center justify-center bg-slate-950/75 p-4 backdrop-blur-sm sm:p-6">
      <div className="flex h-[72vh] w-full max-w-5xl flex-col rounded-3xl border border-slate-700 bg-slate-900 shadow-2xl shadow-slate-950/40">
        <div className="flex items-center justify-between border-b border-slate-800 px-5 py-4">
          <div>
            <div className="text-sm font-semibold text-slate-100">
              {mode === "workspace" ? "选择工作目录" : "选择作业文件"}
            </div>
            <div className="mt-1 font-mono text-xs text-slate-400">{result?.currentPath ?? "读取中..."}</div>
          </div>
          <div className="flex gap-2">
            {mode === "workspace" && result?.currentPath && (
              <button
                onClick={() => onPickDirectory(result.currentPath)}
                className="rounded-2xl border border-cyan-500 bg-cyan-950 px-3 py-2 text-xs text-cyan-200"
              >
                选当前目录
              </button>
            )}
            <button
              onClick={onClose}
              className="rounded-2xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-slate-300"
            >
              关闭
            </button>
          </div>
        </div>

        <div className="flex items-center gap-2 border-b border-slate-800 px-5 py-3 text-xs text-slate-400">
          <button
            onClick={() => onBrowse(result?.rootPath)}
            className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1.5 text-slate-300"
          >
            根目录
          </button>
          {result?.parentPath && (
            <button
              onClick={() => onBrowse(result.parentPath)}
              className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1.5 text-slate-300"
            >
              上一级
            </button>
          )}
        </div>

        <div className="min-h-0 flex-1 overflow-y-auto p-5">
          {browseLoading || !result ? (
            <div className="text-sm text-slate-400">正在读取目录...</div>
          ) : (
            <div className="space-y-2">
              {result.entries.map((entry) => (
                <div
                  key={entry.path}
                  className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-950 px-3 py-3"
                >
                  <div className="min-w-0">
                    <div className="truncate text-sm text-slate-100">{entry.name}</div>
                    <div className="truncate font-mono text-xs text-slate-500">{entry.path}</div>
                  </div>
                  <div className="flex shrink-0 gap-2">
                    {entry.kind === "dir" ? (
                      <>
                        <button
                          onClick={() => onBrowse(entry.path)}
                          className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-300"
                        >
                          打开
                        </button>
                        {mode === "workspace" && (
                          <button
                            onClick={() => onPickDirectory(entry.path)}
                            className="rounded-full border border-cyan-500 bg-cyan-950 px-3 py-1 text-xs text-cyan-200"
                          >
                            选目录
                          </button>
                        )}
                      </>
                    ) : (
                      mode === "file" && (
                        <button
                          onClick={() => onPickFile(entry.path).catch((err) => alert(err.message))}
                          className="rounded-full border border-cyan-500 bg-cyan-950 px-3 py-1 text-xs text-cyan-200"
                        >
                          选文件
                        </button>
                      )
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function findWorkspaceName(workspaces: WorkspaceInfo[], path?: string) {
  if (!path) return "-";
  return workspaces.find((item) => item.path === path)?.name ?? path;
}

function ModeButton({
  active,
  children,
  onClick,
}: {
  active: boolean;
  children: React.ReactNode;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`rounded-full border px-3 py-2 text-xs transition ${
        active
          ? "border-cyan-500 bg-cyan-950 text-cyan-200"
          : "border-slate-700 bg-slate-900 text-slate-400 hover:border-slate-500 hover:text-slate-200"
      }`}
    >
      {children}
    </button>
  );
}

function StatusBadge({
  label,
  value,
  tone = "default",
}: {
  label: string;
  value: number;
  tone?: "default" | "active";
}) {
  return (
    <div
      className={`hidden items-center gap-2 rounded-xl border px-3 py-2 text-xs sm:flex ${
        tone === "active"
          ? "border-amber-400/40 bg-amber-500/10 text-amber-100"
          : "border-slate-700/80 bg-slate-900/80 text-slate-300"
      }`}
    >
      <span className="text-slate-500">{label}</span>
      <span className="font-mono font-semibold text-slate-100">{value}</span>
    </div>
  );
}

function RuntimeChip({
  label,
  tone = "default",
}: {
  label: string;
  tone?: "default" | "success";
}) {
  return (
    <span
      className={`shrink-0 whitespace-nowrap rounded-full border px-3 py-1.5 ${
        tone === "success"
          ? "border-emerald-800 bg-emerald-950 text-emerald-200"
          : "border-slate-800 bg-slate-950 text-slate-400"
      }`}
    >
      {label}
    </span>
  );
}

function TabButton({
  active,
  children,
  onClick,
}: {
  active: boolean;
  children: React.ReactNode;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      onClick={onClick}
      className={`relative whitespace-nowrap rounded-xl px-3.5 py-2 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
        active
          ? "bg-slate-700/80 text-white shadow-inner shadow-white/5 after:absolute after:inset-x-3 after:-bottom-2 after:h-0.5 after:rounded-full after:bg-cyan-400"
          : "text-slate-400 hover:bg-slate-800 hover:text-slate-100"
      }`}
    >
      {children}
    </button>
  );
}
