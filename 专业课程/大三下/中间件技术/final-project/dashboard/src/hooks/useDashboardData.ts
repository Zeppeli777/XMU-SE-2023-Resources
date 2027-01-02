import { useCallback, useEffect, useMemo, useState } from "react";

export type WorkflowState = "running" | "waiting_approval" | "completed" | "failed";

export type NodeState = "pending" | "running" | "waiting_approval" | "completed" | "failed";

export interface WorkflowNode {
  id: string;
  type: "task" | "approval";
  action?: string;
  state: NodeState;
  error?: string;
  message?: string;
}

export interface WorkflowInstance {
  id: string;
  name: string;
  state: WorkflowState;
  nodes: WorkflowNode[];
  context: Record<string, unknown>;
  createdAt: number;
  completedAt?: number;
}

export interface ApprovalInfo {
  id: string;
  workflowId: string;
  nodeId: string;
  message: string;
  status: "pending" | "approved" | "rejected";
}

export interface ServiceStatus {
  name: string;
  instance?: {
    id: string;
    service: string;
    host: string;
    port: number;
  };
  online: boolean;
  error?: string;
}

export interface RuntimeStatus {
  kvEnabled: boolean;
  llm: {
    provider: string;
    baseUrl?: string;
    model: string;
    apiKeyConfigured?: boolean;
    configPath?: string;
  };
}

export interface RuntimeConfigPayload {
  provider: string;
  baseUrl?: string;
  model: string;
  apiKey?: string;
}

export interface WorkspaceInfo {
  name: string;
  path: string;
}

export interface FileSystemEntry {
  name: string;
  path: string;
  kind: "dir" | "file";
}

export interface BrowseResult {
  rootPath: string;
  currentPath: string;
  parentPath?: string;
  entries: FileSystemEntry[];
}

export interface StartWorkflowRequest {
  name: string;
  courseType: string;
  source: string;
  requirement?: string;
  skills: string[];
  workspacePath: string;
}

export interface UploadedAssignment {
  path: string;
  fileName: string;
  sourceType: string;
  extractedText: string;
  preview: string;
  warning?: string;
  workspacePath?: string;
  workspaceName?: string;
}

export interface ReportPayload {
  content: string;
  markdownPath?: string;
  docxPath?: string;
  directory?: string;
  workspacePath?: string;
  assignmentSnapshotPath?: string;
  planPath?: string;
  reviewPath?: string;
  archivePath?: string;
  assignmentRequirement?: string;
  assignmentSource?: string;
  planItems?: string[];
  reviewStatus?: string;
  reviewNotes?: string[];
  analysisPath?: string;
  researchPath?: string;
  solutionPath?: string;
  styleProfilePath?: string;
  solutionDraft?: string;
  researchNotes?: string;
  agentRuns?: Array<{ agent: string; status: string; artifact: string; mode?: string }>;
  generatedArtifacts?: string[];
}

interface RawWorkflowNode {
  id: string;
  type: string;
  action?: string;
  state: string;
  error?: string;
  message?: string;
}

interface RawWorkflowInstance {
  id: string;
  name: string;
  state: string;
  nodes: RawWorkflowNode[];
  context?: Record<string, unknown>;
  createdAt: number;
  completedAt?: number;
}

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:19300";

export const FALLBACK_WORKFLOW_NODES: WorkflowNode[] = [
  { id: "ingest", type: "task", action: "react_ingest", state: "pending" },
  { id: "analyze", type: "task", action: "react_analyze", state: "pending" },
  { id: "style", type: "task", action: "react_style", state: "pending" },
  { id: "plan", type: "task", action: "react_plan", state: "pending" },
  { id: "research", type: "task", action: "react_research", state: "pending" },
  { id: "execute", type: "task", action: "react_execute", state: "pending" },
  { id: "report", type: "task", action: "react_report", state: "pending" },
  { id: "review", type: "task", action: "react_review", state: "pending" },
  { id: "revise", type: "task", action: "react_revise", state: "pending" },
  { id: "approve", type: "approval", message: "等待人工审批", state: "pending" },
  { id: "archive", type: "task", action: "react_archive", state: "pending" },
];

export const NODE_LABELS: Record<string, string> = {
  ingest: "获取作业要求",
  analyze: "需求分析 Agent",
  style: "风格分析 Agent",
  plan: "规划任务",
  research: "调研 Agent",
  execute: "执行 Agent",
  report: "生成报告",
  review: "自动审核",
  revise: "自动修订",
  approve: "人工审批",
  archive: "归档沉淀",
  discover: "发现 KV 服务",
  set_value: "写入 KV",
  verify_value: "读取校验",
};

export const NODE_STATE_META: Record<
  NodeState,
  { color: string; bgClass: string; borderClass: string; textClass: string; glowClass: string }
> = {
  pending: {
    color: "#64748b",
    bgClass: "bg-slate-800/90",
    borderClass: "border-slate-600/70",
    textClass: "text-slate-200",
    glowClass: "shadow-slate-900/40",
  },
  running: {
    color: "#f59e0b",
    bgClass: "bg-amber-500/20",
    borderClass: "border-amber-400/80",
    textClass: "text-amber-100",
    glowClass: "shadow-amber-500/20",
  },
  waiting_approval: {
    color: "#8b5cf6",
    bgClass: "bg-violet-500/20",
    borderClass: "border-violet-400/80",
    textClass: "text-violet-100",
    glowClass: "shadow-violet-500/20",
  },
  completed: {
    color: "#10b981",
    bgClass: "bg-emerald-500/20",
    borderClass: "border-emerald-400/80",
    textClass: "text-emerald-100",
    glowClass: "shadow-emerald-500/20",
  },
  failed: {
    color: "#ef4444",
    bgClass: "bg-rose-500/20",
    borderClass: "border-rose-400/80",
    textClass: "text-rose-100",
    glowClass: "shadow-rose-500/20",
  },
};

export function normalizeNodeState(value: string): NodeState {
  switch (value) {
    case "running":
    case "waiting_approval":
    case "completed":
    case "failed":
      return value;
    default:
      return "pending";
  }
}

export function normalizeWorkflowState(value: string): WorkflowState {
  switch (value) {
    case "waiting_approval":
    case "completed":
    case "failed":
      return value;
    default:
      return "running";
  }
}

export function normalizeWorkflow(raw: RawWorkflowInstance): WorkflowInstance {
  return {
    id: raw.id,
    name: raw.name,
    state: normalizeWorkflowState(raw.state),
    nodes:
      raw.nodes?.map((node) => ({
        id: node.id,
        type: node.type === "approval" ? "approval" : "task",
        action: node.action,
        state: normalizeNodeState(node.state),
        error: node.error,
        message: node.message,
      })) ?? [],
    context: raw.context ?? {},
    createdAt: raw.createdAt,
    completedAt: raw.completedAt,
  };
}

function parseSourceField(source?: string) {
  if (!source) {
    return { type: "-", location: "-" };
  }
  const trimmed = source.trim();
  if (trimmed.startsWith("source: file=")) {
    return { type: "本地文件", location: trimmed.replace("source: file=", "") };
  }
  if (trimmed.startsWith("source: website=")) {
    return { type: "网页", location: trimmed.replace("source: website=", "") };
  }
  if (trimmed.startsWith("source: inline")) {
    return { type: "手动粘贴", location: "内联文本" };
  }
  return { type: "自定义", location: trimmed };
}

function enrichWorkflowContext(workflow: WorkflowInstance): WorkflowInstance {
  const source = typeof workflow.context.source === "string" ? workflow.context.source : undefined;
  const parsed = parseSourceField(source);
  return {
    ...workflow,
    context: {
      ...workflow.context,
      assignmentSourceType:
        workflow.context.assignmentSourceType ?? workflow.context.sourceType ?? parsed.type,
      assignmentSourceLocation:
        workflow.context.assignmentSourceLocation ?? workflow.context.sourceLocation ?? parsed.location,
    },
  };
}

export function getNodeProgress(workflow?: WorkflowInstance) {
  const nodes = workflow?.nodes ?? [];
  if (nodes.length === 0) {
    return { completed: 0, total: 0, percent: 0 };
  }
  const completed = nodes.filter((node) => node.state === "completed").length;
  return {
    completed,
    total: nodes.length,
    percent: Math.round((completed / nodes.length) * 100),
  };
}

export function getWorkflowSummary(workflow?: WorkflowInstance) {
  if (!workflow) {
    return {
      sourceType: "-",
      sourceLocation: "-",
      workspacePath: "-",
      requirement: "",
      runtimeSummary: "尚未启动工作流。",
    };
  }

  const sourceType =
    typeof workflow.context.assignmentSourceType === "string"
      ? workflow.context.assignmentSourceType
      : "-";
  const sourceLocation =
    typeof workflow.context.assignmentSourceLocation === "string"
      ? workflow.context.assignmentSourceLocation
      : "-";
  const workspacePath =
    typeof workflow.context.workspacePath === "string" ? workflow.context.workspacePath : "-";
  const requirement =
    typeof workflow.context.assignmentRequirement === "string"
      ? workflow.context.assignmentRequirement
      : typeof workflow.context.requirement === "string"
        ? workflow.context.requirement
        : "";
  const runtimeSummary =
    typeof workflow.context.summary === "string"
      ? workflow.context.summary
      : workflow.state === "waiting_approval"
        ? "代码、报告和审查结果已生成，等待人工审批。"
        : workflow.state === "completed"
          ? "工作流已完成，产物已经归档。"
          : workflow.state === "failed"
            ? "工作流执行失败，请检查失败节点和错误信息。"
            : "工作流正在执行中。";

  return {
    sourceType,
    sourceLocation,
    workspacePath,
    requirement,
    runtimeSummary,
  };
}

export function useDashboardData() {
  const [workflows, setWorkflows] = useState<WorkflowInstance[]>([]);
  const [approvals, setApprovals] = useState<ApprovalInfo[]>([]);
  const [services, setServices] = useState<ServiceStatus[]>([]);
  const [runtime, setRuntime] = useState<RuntimeStatus | null>(null);
  const [workspaces, setWorkspaces] = useState<WorkspaceInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [workflowResp, approvalResp, serviceResp, runtimeResp, workspaceResp] = await Promise.all([
        fetch(`${API_BASE}/api/workflows`),
        fetch(`${API_BASE}/api/approvals`),
        fetch(`${API_BASE}/api/services`),
        fetch(`${API_BASE}/api/runtime`),
        fetch(`${API_BASE}/api/workspaces`),
      ]);

      if (
        !workflowResp.ok ||
        !approvalResp.ok ||
        !serviceResp.ok ||
        !runtimeResp.ok ||
        !workspaceResp.ok
      ) {
        throw new Error("backend api is not available");
      }

      const rawWorkflows = ((await workflowResp.json()) as RawWorkflowInstance[]).map((item) =>
        enrichWorkflowContext(normalizeWorkflow(item))
      );

      setWorkflows(rawWorkflows);
      setApprovals((await approvalResp.json()) as ApprovalInfo[]);
      setServices((await serviceResp.json()) as ServiceStatus[]);
      setRuntime((await runtimeResp.json()) as RuntimeStatus);
      setWorkspaces((await workspaceResp.json()) as WorkspaceInfo[]);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "unknown error");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const timer = window.setInterval(refresh, 1500);
    return () => window.clearInterval(timer);
  }, [refresh]);

  const startWorkflow = useCallback(
    async (request?: StartWorkflowRequest) => {
      const resp = await fetch(`${API_BASE}/api/workflows`, {
        method: "POST",
        headers: request ? { "Content-Type": "application/json" } : undefined,
        body: request ? JSON.stringify(request) : undefined,
      });
      if (!resp.ok) {
        throw new Error(await resp.text());
      }
      await refresh();
    },
    [refresh]
  );

  const uploadAssignment = useCallback(async (file: File, workspacePath?: string) => {
    const form = new FormData();
    form.append("file", file);
    const query = workspacePath ? `?workspacePath=${encodeURIComponent(workspacePath)}` : "";
    const resp = await fetch(`${API_BASE}/api/uploads/assignment${query}`, {
      method: "POST",
      body: form,
    });
    if (!resp.ok) {
      throw new Error(await resp.text());
    }
    return (await resp.json()) as UploadedAssignment;
  }, []);

  const previewAssignmentFile = useCallback(async (path: string) => {
    const resp = await fetch(`${API_BASE}/api/fs/file?path=${encodeURIComponent(path)}`);
    if (!resp.ok) {
      throw new Error(await resp.text());
    }
    return (await resp.json()) as UploadedAssignment;
  }, []);

  const browseFS = useCallback(async (path?: string) => {
    const query = path ? `?path=${encodeURIComponent(path)}` : "";
    const resp = await fetch(`${API_BASE}/api/fs/browse${query}`);
    if (!resp.ok) {
      throw new Error(await resp.text());
    }
    return (await resp.json()) as BrowseResult;
  }, []);

  const getReport = useCallback(async (workflowId: string) => {
    const resp = await fetch(`${API_BASE}/api/workflows/${encodeURIComponent(workflowId)}/report`);
    if (!resp.ok) {
      throw new Error(await resp.text());
    }
    return (await resp.json()) as ReportPayload;
  }, []);

  const resolveApproval = useCallback(
    async (approvalId: string, action: "approve" | "reject") => {
      const resp = await fetch(
        `${API_BASE}/api/approvals/${encodeURIComponent(approvalId)}/resolve`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ action }),
        }
      );
      if (!resp.ok) {
        throw new Error(await resp.text());
      }
      await refresh();
    },
    [refresh]
  );

  const latestWorkflow = useMemo(
    () => [...workflows].sort((a, b) => b.createdAt - a.createdAt)[0],
    [workflows]
  );

  const saveRuntimeConfig = useCallback(
    async (payload: RuntimeConfigPayload) => {
      const resp = await fetch(`${API_BASE}/api/runtime/config`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!resp.ok) {
        throw new Error(await resp.text());
      }
      await refresh();
      return (await resp.json()) as RuntimeStatus["llm"];
    },
    [refresh]
  );

  return {
    approvals,
    browseFS,
    error,
    getReport,
    latestWorkflow,
    loading,
    previewAssignmentFile,
    refresh,
    resolveApproval,
    runtime,
    saveRuntimeConfig,
    services,
    startWorkflow,
    uploadAssignment,
    workflows,
    workspaces,
  };
}
