// ============================================================================
// State Machine — 工作流状态机
// ============================================================================
// 体现中间件概念：状态机驱动的编排（可靠的状态转换和持久化）
// ============================================================================

import { v4 as uuid } from "uuid";
import {
  WorkflowInstance,
  WorkflowState,
  NodeState,
  NodeInstance,
  WorkflowDefinition,
} from "../types.js";

/**
 * 工作流状态机
 *
 * 职责：
 * 1. 创建工作流实例（从定义生成运行时实例）
 * 2. 管理节点状态转换（含合法性校验）
 * 3. 管理整体工作流状态转换
 * 4. 提供状态快照（用于 Checkpoint）
 */

/** 合法的节点状态转换 */
const VALID_NODE_TRANSITIONS: Record<NodeState, NodeState[]> = {
  [NodeState.PENDING]: [
    NodeState.WAITING_DEPENDENCY,
    NodeState.READY,
    NodeState.SKIPPED,
  ],
  [NodeState.WAITING_DEPENDENCY]: [NodeState.READY, NodeState.SKIPPED],
  [NodeState.READY]: [NodeState.RUNNING, NodeState.SKIPPED],
  [NodeState.RUNNING]: [
    NodeState.COMPLETED,
    NodeState.FAILED,
    NodeState.WAITING_APPROVAL,
  ],
  [NodeState.WAITING_APPROVAL]: [NodeState.COMPLETED, NodeState.FAILED],
  [NodeState.COMPLETED]: [], // 终态
  [NodeState.FAILED]: [NodeState.READY], // 允许重试
  [NodeState.SKIPPED]: [], // 终态
};

/** 合法的工作流状态转换 */
const VALID_WORKFLOW_TRANSITIONS: Record<WorkflowState, WorkflowState[]> = {
  [WorkflowState.CREATED]: [WorkflowState.RUNNING, WorkflowState.CANCELLED],
  [WorkflowState.RUNNING]: [
    WorkflowState.PAUSED,
    WorkflowState.COMPLETED,
    WorkflowState.FAILED,
    WorkflowState.CANCELLED,
  ],
  [WorkflowState.PAUSED]: [
    WorkflowState.RUNNING,
    WorkflowState.CANCELLED,
  ],
  [WorkflowState.COMPLETED]: [], // 终态
  [WorkflowState.FAILED]: [WorkflowState.RUNNING], // 允许重试
  [WorkflowState.CANCELLED]: [], // 终态
};

export class WorkflowStateMachine {
  /** 活跃的工作流实例 */
  private instances: Map<string, WorkflowInstance> = new Map();

  /**
   * 从工作流定义创建实例
   */
  createInstance(workflow: WorkflowDefinition): WorkflowInstance {
    const instanceId = uuid();

    const nodes = new Map<string, NodeInstance>();
    for (const node of workflow.nodes) {
      nodes.set(node.id, {
        nodeId: node.id,
        state: NodeState.PENDING,
        retryCount: 0,
      });
    }

    const instance: WorkflowInstance = {
      instanceId,
      workflowId: workflow.id,
      workflowName: workflow.name,
      state: WorkflowState.CREATED,
      nodes,
      createdAt: Date.now(),
      context: {},
      pendingApprovals: [],
    };

    this.instances.set(instanceId, instance);
    return instance;
  }

  /**
   * 转换节点状态（含合法性校验）
   */
  transitionNode(
    instanceId: string,
    nodeId: string,
    newState: NodeState,
    metadata?: Partial<Pick<NodeInstance, "output" | "error" | "assignedAgent">>
  ): { oldState: NodeState; node: NodeInstance } {
    const instance = this.getInstance(instanceId);
    const node = instance.nodes.get(nodeId);
    if (!node) {
      throw new Error(
        `节点 "${nodeId}" 不在工作流实例 "${instanceId}" 中`
      );
    }

    const oldState = node.state;
    const allowedTransitions = VALID_NODE_TRANSITIONS[oldState];

    if (!allowedTransitions.includes(newState)) {
      throw new Error(
        `非法节点状态转换: ${nodeId} [${oldState}] → [${newState}]. ` +
          `允许的转换: ${allowedTransitions.join(", ")}`
      );
    }

    // 更新节点状态
    node.state = newState;

    // 更新时间戳
    if (newState === NodeState.RUNNING && !node.startedAt) {
      node.startedAt = Date.now();
    }
    if (
      newState === NodeState.COMPLETED ||
      newState === NodeState.FAILED ||
      newState === NodeState.SKIPPED
    ) {
      node.completedAt = Date.now();
    }

    // 合并元数据
    if (metadata) {
      Object.assign(node, metadata);
    }

    return { oldState, node };
  }

  /**
   * 转换工作流状态
   */
  transitionWorkflow(
    instanceId: string,
    newState: WorkflowState
  ): { oldState: WorkflowState; instance: WorkflowInstance } {
    const instance = this.getInstance(instanceId);
    const oldState = instance.state;
    const allowedTransitions = VALID_WORKFLOW_TRANSITIONS[oldState];

    if (!allowedTransitions.includes(newState)) {
      throw new Error(
        `非法工作流状态转换: ${instanceId} [${oldState}] → [${newState}]. ` +
          `允许的转换: ${allowedTransitions.join(", ")}`
      );
    }

    instance.state = newState;

    if (newState === WorkflowState.RUNNING && !instance.startedAt) {
      instance.startedAt = Date.now();
    }
    if (
      newState === WorkflowState.COMPLETED ||
      newState === WorkflowState.FAILED ||
      newState === WorkflowState.CANCELLED
    ) {
      instance.completedAt = Date.now();
    }

    return { oldState, instance };
  }

  /**
   * 获取工作流实例
   */
  getInstance(instanceId: string): WorkflowInstance {
    const instance = this.instances.get(instanceId);
    if (!instance) {
      throw new Error(`工作流实例不存在: "${instanceId}"`);
    }
    return instance;
  }

  /**
   * 获取所有活跃实例（非终态）
   */
  getActiveInstances(): WorkflowInstance[] {
    const terminalStates: WorkflowState[] = [
      WorkflowState.COMPLETED,
      WorkflowState.CANCELLED,
    ];
    return Array.from(this.instances.values()).filter(
      (i) => !terminalStates.includes(i.state)
    );
  }

  /**
   * 获取所有实例（包括已完成的）
   */
  getAllInstances(): WorkflowInstance[] {
    return Array.from(this.instances.values());
  }

  /**
   * 检查工作流是否全部节点完成（终态判断）
   */
  isWorkflowComplete(instanceId: string): boolean {
    const instance = this.getInstance(instanceId);
    const terminalStates: NodeState[] = [
      NodeState.COMPLETED,
      NodeState.SKIPPED,
    ];
    return Array.from(instance.nodes.values()).every((n) =>
      terminalStates.includes(n.state)
    );
  }

  /**
   * 检查工作流是否包含失败节点
   */
  hasFailedNodes(instanceId: string): boolean {
    const instance = this.getInstance(instanceId);
    return Array.from(instance.nodes.values()).some(
      (n) => n.state === NodeState.FAILED
    );
  }

  /**
   * 生成 Checkpoint 快照（用于持久化）
   */
  snapshot(instanceId: string): WorkflowInstance {
    const instance = this.getInstance(instanceId);
    // 深拷贝（简化版：JSON 序列化）
    return JSON.parse(JSON.stringify(instance, replacer), reviver) as WorkflowInstance;
  }

  /**
   * 从快照恢复实例（用于断点续跑）
   */
  restore(snapshot: WorkflowInstance): void {
    this.instances.set(snapshot.instanceId, snapshot);
  }

  /**
   * 移除实例
   */
  removeInstance(instanceId: string): void {
    this.instances.delete(instanceId);
  }
}

/** JSON 序列化：Map → Array */
function replacer(_key: string, value: unknown): unknown {
  if (value instanceof Map) {
    return {
      __type: "Map",
      entries: Array.from(value.entries()),
    };
  }
  return value;
}

/** JSON 反序列化：Array → Map */
function reviver(_key: string, value: unknown): unknown {
  if (
    value &&
    typeof value === "object" &&
    "__type" in value &&
    (value as Record<string, unknown>).__type === "Map"
  ) {
    return new Map(
      (value as unknown as { entries: [string, unknown][] }).entries
    );
  }
  return value;
}
