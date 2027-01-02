// ============================================================================
// Scheduler — 工作流调度器
// ============================================================================
// 体现中间件概念：编排调度、事件驱动、依赖解析、并行执行
// 这是编排中间件的核心执行引擎，将 DAG 定义转换为实际运行
// ============================================================================

import { EventEmitter } from "events";
import {
  WorkflowDefinition,
  WorkflowInstance,
  NodeState,
  WorkflowState,
  NodeInstance,
  Envelope,
  MessageType,
  SystemTopics,
} from "../types.js";
import { MessageBus } from "../message-bus/bus.js";
import { ServiceRegistry } from "../registry/registry.js";
import { ApprovalGateway } from "../approval/gateway.js";
import { DagEngine } from "./dag-engine.js";
import { WorkflowStateMachine } from "./state-machine.js";
import {
  SchedulerCallbacks,
  NodeExecutionContext,
} from "./types.js";

/**
 * 调度器事件
 */
export interface SchedulerEvents {
  "node:state-change": (
    instanceId: string,
    nodeId: string,
    oldState: NodeState,
    newState: NodeState
  ) => void;
  "workflow:state-change": (
    instanceId: string,
    oldState: WorkflowState,
    newState: WorkflowState
  ) => void;
  "workflow:completed": (instance: WorkflowInstance) => void;
  "workflow:failed": (instance: WorkflowInstance, error: Error) => void;
  "approval:required": (instanceId: string, nodeId: string) => void;
}

/**
 * 工作流调度器
 *
 * 核心流程：
 * 1. 接收 WorkflowDefinition → 创建实例 → DAG 解析
 * 2. 拓扑排序 → 分层执行
 * 3. 事件驱动：订阅节点完成消息 → 检查依赖 → 触发后继节点
 * 4. 遇到 approval 节点 → 暂停 → 等待 Approval Gateway 回调
 * 5. 所有节点完成 → 工作流完成
 */
export class Scheduler extends EventEmitter {
  private dagEngine: DagEngine;
  private stateMachine: WorkflowStateMachine;
  private runningWorkflows: Set<string> = new Set();

  constructor(
    private messageBus: MessageBus,
    private registry: ServiceRegistry,
    private approvalGateway: ApprovalGateway
  ) {
    super();
    this.dagEngine = new DagEngine();
    this.stateMachine = new WorkflowStateMachine();
  }

  /**
   * 提交工作流定义并开始执行
   */
  async submit(workflow: WorkflowDefinition): Promise<WorkflowInstance> {
    // 1. 加载 DAG（校验合法性）
    this.dagEngine.load(workflow);

    // 2. 创建工作流实例
    const instance = this.stateMachine.createInstance(workflow);

    // 3. 设置为运行状态
    this.stateMachine.transitionWorkflow(
      instance.instanceId,
      WorkflowState.RUNNING
    );
    this.runningWorkflows.add(instance.instanceId);

    // 4. 发布系统事件
    await this.messageBus.publish(SystemTopics.WORKFLOW_STARTED, {
      version: "1.0",
      messageId: "",
      correlationId: instance.instanceId,
      traceId: instance.instanceId,
      sourceAgent: "scheduler",
      topic: SystemTopics.WORKFLOW_STARTED,
      type: MessageType.EVENT,
      payload: { instanceId: instance.instanceId, workflowId: workflow.id },
      timestamp: Date.now(),
    });

    // 5. 启动入口节点
    const entryNodes = this.dagEngine.getEntryNodes();

    // 初始将所有入口节点标记为 READY（入口节点无依赖）
    for (const nodeId of entryNodes) {
      this.stateMachine.transitionNode(
        instance.instanceId,
        nodeId,
        NodeState.READY
      );
    }

    // 启动调度循环
    await this.dispatchReadyNodes(instance.instanceId);

    return instance;
  }

  /**
   * 调度所有就绪节点
   */
  private async dispatchReadyNodes(instanceId: string): Promise<void> {
    const instance = this.stateMachine.getInstance(instanceId);

    for (const [nodeId, node] of instance.nodes) {
      if (node.state !== NodeState.READY) continue;

      const def = this.dagEngine.getNode(nodeId);
      if (!def) continue;

      if (def.type === "approval") {
        await this.handleApprovalNode(instanceId, nodeId, def);
      } else if (def.type === "agent") {
        await this.handleAgentNode(instanceId, nodeId, def);
      }
      // parallel / condition 节点在 MVP 中暂作占位
    }
  }

  /**
   * 处理 Agent 节点：按能力路由到 Agent 执行
   */
  private async handleAgentNode(
    instanceId: string,
    nodeId: string,
    def: { agentCapability?: string; inputMapping?: Record<string, string> }
  ): Promise<void> {
    const capability = def.agentCapability;
    if (!capability) {
      throw new Error(
        `Agent 节点 "${nodeId}" 缺少 agentCapability 配置`
      );
    }

    // 转换状态：READY → RUNNING
    this.emitNodeChange(
      instanceId,
      nodeId,
      NodeState.READY,
      NodeState.RUNNING
    );
    this.stateMachine.transitionNode(instanceId, nodeId, NodeState.RUNNING);

    // 查找可用 Agent
    const agents = await this.registry.findByCapability(capability);
    if (agents.length === 0) {
      throw new Error(
        `没有可用的 Agent 提供能力: "${capability}"`
      );
    }

    // 选择第一个 ONLINE 或 BUSY 的 Agent
    const agent = agents.find(
      (a) => a.status === "online" || a.status === "busy"
    );
    if (!agent) {
      // 所有 Agent 都离线 → 标记失败
      this.stateMachine.transitionNode(instanceId, nodeId, NodeState.FAILED, {
        error: `能力 "${capability}" 的所有 Agent 均离线`,
      });
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.RUNNING,
        NodeState.FAILED
      );
      return;
    }

    // 构建执行上下文
    const instance = this.stateMachine.getInstance(instanceId);
    const context: NodeExecutionContext = {
      instanceId,
      workflowId: instance.workflowId,
      nodeId,
      capability,
      input: this.resolveInput(def.inputMapping, instance.context),
      workflowContext: instance.context,
    };

    // 发布 Command 消息到目标 Agent
    const envelope: Envelope<NodeExecutionContext> = {
      version: "1.0",
      messageId: "",
      correlationId: instanceId,
      traceId: instanceId,
      sourceAgent: "scheduler",
      targetAgent: agent.id,
      topic: `task.${instance.workflowId}.${nodeId}.execute`,
      type: MessageType.COMMAND,
      payload: context,
      timestamp: Date.now(),
    };

    try {
      await this.messageBus.publish(envelope.topic, envelope);
    } catch {
      this.stateMachine.transitionNode(instanceId, nodeId, NodeState.FAILED, {
        error: "消息发布失败",
      });
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.RUNNING,
        NodeState.FAILED
      );
    }
  }

  /**
   * 处理审批节点：暂停工作流，等待人工确认
   */
  private async handleApprovalNode(
    instanceId: string,
    nodeId: string,
    def: { approvalConfig?: { message: string; actions: string[]; timeout: number } }
  ): Promise<void> {
    const config = def.approvalConfig;
    if (!config) {
      throw new Error(`审批节点 "${nodeId}" 缺少 approvalConfig`);
    }

    // 转换状态：READY → WAITING_APPROVAL
    this.stateMachine.transitionNode(
      instanceId,
      nodeId,
      NodeState.WAITING_APPROVAL
    );
    this.emitNodeChange(
      instanceId,
      nodeId,
      NodeState.READY,
      NodeState.WAITING_APPROVAL
    );

    // 暂停工作流
    this.stateMachine.transitionWorkflow(instanceId, WorkflowState.PAUSED);
    this.emit(
      "workflow:state-change",
      instanceId,
      WorkflowState.RUNNING,
      WorkflowState.PAUSED
    );

    // 发起审批请求
    await this.approvalGateway.requestApproval({
      workflowId: this.stateMachine.getInstance(instanceId).workflowId,
      nodeId,
      instanceId,
      message: config.message,
      context: {},
      actions: config.actions as import("../types.js").ApprovalAction[],
      timeout: config.timeout,
    });
  }

  /**
   * 节点执行完成回调（由 Agent 调用）
   */
  async onNodeCompleted(
    instanceId: string,
    nodeId: string,
    output: Record<string, unknown>
  ): Promise<void> {
    const instance = this.stateMachine.getInstance(instanceId);

    // 更新节点状态
    this.emitNodeChange(
      instanceId,
      nodeId,
      NodeState.RUNNING,
      NodeState.COMPLETED
    );
    this.stateMachine.transitionNode(
      instanceId,
      nodeId,
      NodeState.COMPLETED,
      { output }
    );

    // 将输出合并到全局上下文
    instance.context[nodeId] = output;

    // 通知依赖此节点的后继节点
    await this.onDependencyResolved(instanceId, nodeId);
  }

  /**
   * 节点执行失败回调
   */
  async onNodeFailed(
    instanceId: string,
    nodeId: string,
    error: string
  ): Promise<void> {
    const instance = this.stateMachine.getInstance(instanceId);
    const node = instance.nodes.get(nodeId)!;
    const def = this.dagEngine.getNode(nodeId);
    const maxRetries = def?.maxRetries ?? 3;

    if (node.retryCount < maxRetries) {
      // 重试
      node.retryCount++;
      this.stateMachine.transitionNode(instanceId, nodeId, NodeState.READY, {
        error,
      });
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.RUNNING,
        NodeState.READY
      );
      // 重新调度
      await this.dispatchReadyNodes(instanceId);
    } else {
      // 超过重试次数 → 标记失败
      this.stateMachine.transitionNode(instanceId, nodeId, NodeState.FAILED, {
        error: `重试 ${maxRetries} 次后仍失败: ${error}`,
      });
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.RUNNING,
        NodeState.FAILED
      );

      // 检查是否整个工作流失败
      await this.checkWorkflowStatus(instanceId);
    }
  }

  /**
   * 审批完成回调（由 Approval Gateway 调用）
   */
  async onApprovalResolved(
    instanceId: string,
    nodeId: string,
    approved: boolean
  ): Promise<void> {
    if (approved) {
      this.stateMachine.transitionNode(
        instanceId,
        nodeId,
        NodeState.COMPLETED
      );
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.WAITING_APPROVAL,
        NodeState.COMPLETED
      );
    } else {
      this.stateMachine.transitionNode(instanceId, nodeId, NodeState.FAILED, {
        error: "用户拒绝审批",
      });
      this.emitNodeChange(
        instanceId,
        nodeId,
        NodeState.WAITING_APPROVAL,
        NodeState.FAILED
      );
    }

    // 恢复工作流
    this.stateMachine.transitionWorkflow(instanceId, WorkflowState.RUNNING);
    this.emit(
      "workflow:state-change",
      instanceId,
      WorkflowState.PAUSED,
      WorkflowState.RUNNING
    );

    // 继续调度后继节点
    await this.onDependencyResolved(instanceId, nodeId);
    await this.checkWorkflowStatus(instanceId);
  }

  /**
   * 依赖满足后的级联调度
   */
  private async onDependencyResolved(
    instanceId: string,
    completedNodeId: string
  ): Promise<void> {
    const instance = this.stateMachine.getInstance(instanceId);

    // 找出所有后继节点
    const successors = this.dagEngine.getSuccessors(completedNodeId);

    // 收集所有已完成和跳过的节点
    const completed = new Set<string>();
    const skipped = new Set<string>();
    for (const [nid, n] of instance.nodes) {
      if (n.state === NodeState.COMPLETED) completed.add(nid);
      if (n.state === NodeState.SKIPPED) skipped.add(nid);
    }

    // 检查每个后继节点的依赖是否全部满足
    for (const succId of successors) {
      const succNode = instance.nodes.get(succId)!;
      if (succNode.state !== NodeState.WAITING_DEPENDENCY) continue;

      if (this.dagEngine.areDependenciesMet(succId, completed, skipped)) {
        this.stateMachine.transitionNode(instanceId, succId, NodeState.READY);
      }
    }

    // 调度所有就绪节点
    await this.dispatchReadyNodes(instanceId);
  }

  /**
   * 检查工作流整体状态（完成 / 失败）
   */
  private async checkWorkflowStatus(instanceId: string): Promise<void> {
    const instance = this.stateMachine.getInstance(instanceId);

    if (this.stateMachine.hasFailedNodes(instanceId)) {
      // 存在失败节点
      this.stateMachine.transitionWorkflow(instanceId, WorkflowState.FAILED);
      this.emit("workflow:failed", instance, new Error("存在失败节点"));
      this.runningWorkflows.delete(instanceId);
      await this.messageBus.publish(SystemTopics.WORKFLOW_FAILED, {
        version: "1.0",
        messageId: "",
        correlationId: instanceId,
        traceId: instanceId,
        sourceAgent: "scheduler",
        topic: SystemTopics.WORKFLOW_FAILED,
        type: MessageType.EVENT,
        payload: { instanceId },
        timestamp: Date.now(),
      });
    } else if (this.stateMachine.isWorkflowComplete(instanceId)) {
      // 全部完成
      this.stateMachine.transitionWorkflow(instanceId, WorkflowState.COMPLETED);
      this.emit("workflow:completed", instance);
      this.runningWorkflows.delete(instanceId);
      await this.messageBus.publish(SystemTopics.WORKFLOW_COMPLETED, {
        version: "1.0",
        messageId: "",
        correlationId: instanceId,
        traceId: instanceId,
        sourceAgent: "scheduler",
        topic: SystemTopics.WORKFLOW_COMPLETED,
        type: MessageType.EVENT,
        payload: { instanceId },
        timestamp: Date.now(),
      });
    }
  }

  /**
   * 取消工作流
   */
  async cancel(instanceId: string): Promise<void> {
    this.stateMachine.transitionWorkflow(instanceId, WorkflowState.CANCELLED);
    this.runningWorkflows.delete(instanceId);
  }

  /**
   * 获取工作流实例
   */
  getInstance(instanceId: string): WorkflowInstance {
    return this.stateMachine.getInstance(instanceId);
  }

  /**
   * 获取所有实例
   */
  getAllInstances(): WorkflowInstance[] {
    return this.stateMachine.getAllInstances();
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  private emitNodeChange(
    instanceId: string,
    nodeId: string,
    oldState: NodeState,
    newState: NodeState
  ): void {
    this.emit("node:state-change", instanceId, nodeId, oldState, newState);
  }

  private resolveInput(
    mapping: Record<string, string> | undefined,
    context: Record<string, unknown>
  ): Record<string, unknown> {
    if (!mapping) return {};
    const resolved: Record<string, unknown> = {};
    for (const [key, path] of Object.entries(mapping)) {
      // 支持点号路径：nodeId.field → context[nodeId][field]
      const parts = path.split(".");
      let value: unknown = context;
      for (const part of parts) {
        if (value && typeof value === "object") {
          value = (value as Record<string, unknown>)[part];
        } else {
          value = undefined;
          break;
        }
      }
      resolved[key] = value;
    }
    return resolved;
  }
}
