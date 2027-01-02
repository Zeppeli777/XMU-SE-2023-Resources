// ============================================================================
// Agent Harness — Core Type Definitions
// ============================================================================

import { z } from "zod";

// ---------------------------------------------------------------------------
// Message Bus Types
// ---------------------------------------------------------------------------

/** 消息类型枚举 */
export enum MessageType {
  /** 事件通知（广播，1:N） */
  EVENT = "event",
  /** 指令（点对点，1:1） */
  COMMAND = "command",
  /** 查询（请求-响应，1:1） */
  QUERY = "query",
  /** 审批请求（人机协同） */
  APPROVAL = "approval",
}

/** 统一消息信封 */
export interface Envelope<T = unknown> {
  /** 协议版本 */
  version: "1.0";
  /** 唯一消息 ID（UUID v4） */
  messageId: string;
  /** 关联 ID，绑定到工作流实例 */
  correlationId: string;
  /** 分布式追踪 ID */
  traceId: string;
  /** 路由主题 */
  topic: string;
  /** 发送方 Agent ID */
  sourceAgent: string;
  /** 目标 Agent ID（点对点时使用） */
  targetAgent?: string;
  /** 消息类型 */
  type: MessageType;
  /** 载荷数据 */
  payload: T;
  /** 幂等 Key */
  idempotencyKey?: string;
  /** 时间戳 (Unix ms) */
  timestamp: number;
  /** 消息存活时间 (ms)，超时后丢弃 */
  ttl?: number;
  /** 已重试次数 */
  retryCount?: number;
}

// ---------------------------------------------------------------------------
// Workflow / DAG Types
// ---------------------------------------------------------------------------

/** 工作流节点状态 */
export enum NodeState {
  PENDING = "pending",
  WAITING_DEPENDENCY = "waiting_dependency",
  READY = "ready",
  RUNNING = "running",
  WAITING_APPROVAL = "waiting_approval",
  COMPLETED = "completed",
  FAILED = "failed",
  SKIPPED = "skipped",
}

/** 工作流实例整体状态 */
export enum WorkflowState {
  CREATED = "created",
  RUNNING = "running",
  PAUSED = "paused",
  COMPLETED = "completed",
  FAILED = "failed",
  CANCELLED = "cancelled",
}

/** DAG 节点定义 */
export interface WorkflowNode {
  id: string;
  type: "agent" | "approval" | "parallel" | "condition";
  /** type="agent" 时，路由到此能力的 Agent */
  agentCapability?: string;
  /** 审批配置（type="approval" 时必填） */
  approvalConfig?: ApprovalConfig;
  /** 输入参数映射：topic → 变量名 */
  inputMapping?: Record<string, string>;
  /** 节点描述 */
  description?: string;
  /** 节点超时时间 (ms) */
  timeout?: number;
  /** 最大重试次数 */
  maxRetries?: number;
}

/** 审批节点配置 */
export interface ApprovalConfig {
  /** 审批提示消息 */
  message: string;
  /** 可选操作 */
  actions: ApprovalAction[];
  /** 超时时间 (ms) */
  timeout: number;
  /** 超时默认操作 */
  timeoutAction?: ApprovalAction;
}

/** 审批操作 */
export enum ApprovalAction {
  APPROVE = "approve",
  MODIFY = "modify",
  REJECT = "reject",
}

/** DAG 边定义 */
export interface WorkflowEdge {
  from: string;
  to: string;
  /** 边的条件（condition 节点用） */
  condition?: string;
}

/** 工作流定义 */
export interface WorkflowDefinition {
  id: string;
  name: string;
  description?: string;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  config: WorkflowConfig;
}

/** 工作流配置 */
export interface WorkflowConfig {
  /** 全局最大重试次数 */
  maxRetries: number;
  /** 全局超时时间 (ms) */
  timeout: number;
  /** 审批超时时间 (ms) */
  approvalTimeout: number;
  /** 并发执行的最大节点数 */
  maxConcurrency?: number;
}

// ---------------------------------------------------------------------------
// Workflow Instance (运行时状态)
// ---------------------------------------------------------------------------

/** 节点运行时状态 */
export interface NodeInstance {
  nodeId: string;
  state: NodeState;
  input?: Record<string, unknown>;
  output?: Record<string, unknown>;
  error?: string;
  startedAt?: number;
  completedAt?: number;
  retryCount: number;
  assignedAgent?: string;
}

/** 工作流运行时实例 */
export interface WorkflowInstance {
  instanceId: string;
  workflowId: string;
  workflowName: string;
  state: WorkflowState;
  nodes: Map<string, NodeInstance>;
  /** 工作流创建时间 */
  createdAt: number;
  /** 工作流开始执行时间 */
  startedAt?: number;
  /** 工作流完成时间 */
  completedAt?: number;
  /** Checkpoint 快照 */
  lastCheckpoint?: number;
  /** 全局上下文（节点间共享数据） */
  context: Record<string, unknown>;
  /** 审批请求列表 */
  pendingApprovals: string[];
}

// ---------------------------------------------------------------------------
// Service Registry Types
// ---------------------------------------------------------------------------

/** Agent 在线状态 */
export enum AgentStatus {
  ONLINE = "online",
  BUSY = "busy",
  OFFLINE = "offline",
}

/** Agent 注册记录 */
export interface AgentRecord {
  id: string;
  name: string;
  capabilities: string[];
  /** 通信端点（内存地址或网络地址） */
  endpoint: string;
  status: AgentStatus;
  metadata?: Record<string, unknown>;
  registeredAt: number;
  lastHeartbeat: number;
}

// ---------------------------------------------------------------------------
// Approval Types
// ---------------------------------------------------------------------------

/** 风格对比信息 */
export interface StyleDiff {
  field: string;
  oldValue: string;
  newValue: string;
  similarity: number; // 0-1
}

/** 审批请求 */
export interface ApprovalRequest {
  id: string;
  workflowId: string;
  nodeId: string;
  instanceId: string;
  message: string;
  context: {
    reportPreview?: string;
    codePreview?: string;
    styleDiff?: StyleDiff[];
  };
  actions: ApprovalAction[];
  timeout: number;
  createdAt: number;
}

/** 审批结果 */
export interface ApprovalResult {
  approvalId: string;
  action: ApprovalAction;
  comment?: string;
  respondedAt: number;
}

// ---------------------------------------------------------------------------
// Knowledge Base / Style Types
// ---------------------------------------------------------------------------

/** 代码风格指纹 */
export interface CodeStyleFingerprint {
  indentType: "space" | "tab";
  indentSize: number;
  quoteStyle: "single" | "double";
  commentStyle: "JSDoc" | "inline" | "block";
  namingConvention: "camelCase" | "snake_case" | "PascalCase";
  errorHandling: "try-catch" | "result-type" | "assert";
  preferTypes: boolean;
}

/** 报告风格指纹 */
export interface ReportStyleFingerprint {
  chapterOrder: string[];
  tablePreferred: boolean;
  diagramTool: "mermaid" | "plantuml" | "none";
  codeBlockLanguage: string;
  thinkingTone: "concise" | "detailed" | "academic";
  preferBulletPoints: boolean;
  avgSectionLength: number;
}

/** 用户风格指纹 */
export interface StyleFingerprint {
  userId: string;
  updatedAt: number;
  codeStyle: CodeStyleFingerprint;
  reportStyle: ReportStyleFingerprint;
  templateRefs: {
    experimentReport: string;
    codeHeader: string;
    readme: string;
  };
}

/** 模板记录 */
export interface TemplateRecord {
  id: string;
  name: string;
  type: "report" | "code" | "readme";
  format: "markdown" | "latex" | "plain";
  content: string;
  variables: string[];
  userId: string;
  courseId?: string;
  createdAt: number;
  usageCount: number;
}

/** 向量文档 */
export interface VectorDocument {
  id: string;
  content: string;
  embedding: number[];
  metadata: {
    userId: string;
    courseId?: string;
    assignmentType: string;
    sourceFile: string;
    chunkIndex: number;
    timestamp: number;
  };
}

// ---------------------------------------------------------------------------
// Zod Schemas (Runtime Validation)
// ---------------------------------------------------------------------------

export const WorkflowNodeSchema = z.object({
  id: z.string(),
  type: z.enum(["agent", "approval", "parallel", "condition"]),
  agentCapability: z.string().optional(),
  approvalConfig: z
    .object({
      message: z.string(),
      actions: z.array(z.nativeEnum(ApprovalAction)),
      timeout: z.number().positive(),
      timeoutAction: z.nativeEnum(ApprovalAction).optional(),
    })
    .optional(),
  inputMapping: z.record(z.string()).optional(),
  description: z.string().optional(),
  timeout: z.number().positive().optional(),
  maxRetries: z.number().int().nonnegative().optional(),
});

export const WorkflowEdgeSchema = z.object({
  from: z.string(),
  to: z.string(),
  condition: z.string().optional(),
});

export const WorkflowDefinitionSchema = z.object({
  id: z.string(),
  name: z.string(),
  description: z.string().optional(),
  nodes: z.array(WorkflowNodeSchema),
  edges: z.array(WorkflowEdgeSchema),
  config: z.object({
    maxRetries: z.number().int().nonnegative(),
    timeout: z.number().positive(),
    approvalTimeout: z.number().positive(),
    maxConcurrency: z.number().int().positive().optional(),
  }),
});

export const EnvelopeSchema = z.object({
  version: z.literal("1.0"),
  messageId: z.string().uuid(),
  correlationId: z.string(),
  traceId: z.string(),
  topic: z.string(),
  sourceAgent: z.string(),
  targetAgent: z.string().optional(),
  type: z.nativeEnum(MessageType),
  payload: z.unknown(),
  idempotencyKey: z.string().optional(),
  timestamp: z.number(),
  ttl: z.number().positive().optional(),
  retryCount: z.number().int().nonnegative().optional(),
});

// ---------------------------------------------------------------------------
// Message Handler Types
// ---------------------------------------------------------------------------

/** 消息处理函数签名 */
export type MessageHandler<T = unknown> = (
  envelope: Envelope<T>
) => Promise<void>;

/** 订阅句柄 */
export interface Subscription {
  id: string;
  topic: string;
  unsubscribe: () => Promise<void>;
}

// ---------------------------------------------------------------------------
// Event Types (System Events)
// ---------------------------------------------------------------------------

/** 系统事件主题常量 */
export const SystemTopics = {
  // Agent 生命周期
  AGENT_REGISTERED: "system.agent.registered",
  AGENT_DEREGISTERED: "system.agent.deregistered",
  AGENT_HEARTBEAT: "system.agent.heartbeat",
  AGENT_OFFLINE: "system.agent.offline",

  // 工作流生命周期
  WORKFLOW_CREATED: "system.workflow.created",
  WORKFLOW_STARTED: "system.workflow.started",
  WORKFLOW_COMPLETED: "system.workflow.completed",
  WORKFLOW_FAILED: "system.workflow.failed",
  WORKFLOW_CANCELLED: "system.workflow.cancelled",
  WORKFLOW_PAUSED: "system.workflow.paused",

  // 节点生命周期
  NODE_STARTED: "system.node.started",
  NODE_COMPLETED: "system.node.completed",
  NODE_FAILED: "system.node.failed",

  // 审批
  APPROVAL_REQUESTED: "system.approval.requested",
  APPROVAL_RESOLVED: "system.approval.resolved",

  // 任务（Agent 间业务通信 Topic 模式）
  TASK_PREFIX: "task",
} as const;

/** 构造业务 Topic */
export function taskTopic(
  workflowId: string,
  nodeId: string,
  action: string
): string {
  return `${SystemTopics.TASK_PREFIX}.${workflowId}.${nodeId}.${action}`;
}
