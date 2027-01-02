// ============================================================================
// Orchestrator Types — 编排引擎专用类型
// ============================================================================

import {
  WorkflowDefinition,
  WorkflowInstance,
  NodeState,
  WorkflowState,
  NodeInstance,
} from "../types.js";

/** DAG 邻接表：节点 ID → 后继节点 ID 列表 */
export type AdjacencyList = Map<string, string[]>;

/** DAG 反向邻接表：节点 ID → 前置节点 ID 列表（用于依赖检查） */
export type ReverseAdjacencyList = Map<string, string[]>;

/** 拓扑排序结果：按执行层级分组 */
export interface TopologicalLayers {
  /** 每层包含的节点 ID 列表（同层可并行执行） */
  layers: string[][];
  /** 节点 ID → 所属层级索引 */
  nodeLayer: Map<string, number>;
}

/** 调度器事件回调 */
export interface SchedulerCallbacks {
  /** 节点状态变更时回调 */
  onNodeStateChange: (
    instanceId: string,
    nodeId: string,
    oldState: NodeState,
    newState: NodeState
  ) => void;

  /** 工作流状态变更时回调 */
  onWorkflowStateChange: (
    instanceId: string,
    oldState: WorkflowState,
    newState: WorkflowState
  ) => void;

  /** 需要调度 Agent 执行时回调 */
  onAgentDispatch: (
    instanceId: string,
    nodeId: string,
    capability: string,
    input: Record<string, unknown>
  ) => Promise<void>;

  /** 需要发起审批时回调 */
  onApprovalRequired: (
    instanceId: string,
    nodeId: string
  ) => Promise<void>;

  /** 工作流完成时回调 */
  onWorkflowCompleted: (instance: WorkflowInstance) => Promise<void>;

  /** 工作流失败时回调 */
  onWorkflowFailed: (
    instance: WorkflowInstance,
    error: Error
  ) => Promise<void>;
}

/** 节点执行上下文（传递给 Agent 的运行时信息） */
export interface NodeExecutionContext {
  instanceId: string;
  workflowId: string;
  nodeId: string;
  capability: string;
  input: Record<string, unknown>;
  /** 工作流全局上下文（前置节点输出） */
  workflowContext: Record<string, unknown>;
}
