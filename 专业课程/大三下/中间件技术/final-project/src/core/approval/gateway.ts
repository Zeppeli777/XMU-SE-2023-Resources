// ============================================================================
// Approval Gateway — 人机协同网关
// ============================================================================
// 体现中间件概念：人机协同（Human-in-the-Loop）、审批工作流
// 类比 BPEL Human Task / Camunda User Task，但面向 AI Agent 编排场景
// ============================================================================

import { v4 as uuid } from "uuid";
import { EventEmitter } from "events";
import {
  ApprovalRequest,
  ApprovalResult,
  ApprovalAction,
  SystemTopics,
  Envelope,
  MessageType,
} from "../types.js";
import { MessageBus } from "../message-bus/bus.js";

/**
 * 审批网关事件
 */
export interface ApprovalGatewayEvents {
  "approval:requested": (request: ApprovalRequest) => void;
  "approval:resolved": (result: ApprovalResult) => void;
  "approval:timeout": (request: ApprovalRequest) => void;
}

/**
 * 人机协同审批网关
 *
 * 核心流程：
 * 1. Scheduler 遇到 approval 节点 → 调用 requestApproval()
 * 2. Gateway 生成审批请求 → 发布到消息总线 + 通知 Dashboard
 * 3. 工作流挂起，等待人工操作
 * 4. 用户操作 → resolveApproval() → 通知 Scheduler 恢复工作流
 * 5. 超时未操作 → 按超时策略自动处理
 */
export class ApprovalGateway extends EventEmitter {
  /** 待处理的审批请求 */
  private pending: Map<string, ApprovalRequest> = new Map();
  /** 审批超时定时器 */
  private timers: Map<string, NodeJS.Timeout> = new Map();
  /** 审批结果 */
  private resolved: Map<string, ApprovalResult> = new Map();

  constructor(private messageBus: MessageBus) {
    super();
  }

  /**
   * 发起审批请求
   */
  async requestApproval(
    req: Omit<ApprovalRequest, "id" | "createdAt">
  ): Promise<ApprovalRequest> {
    const id = req.instanceId + ":" + req.nodeId;
    const full: ApprovalRequest = {
      ...req,
      id,
      createdAt: Date.now(),
    };

    this.pending.set(id, full);

    // 设置超时定时器
    if (full.timeout > 0) {
      const timer = setTimeout(() => {
        this.handleTimeout(id);
      }, full.timeout);
      this.timers.set(id, timer);
    }

    // 发布审批请求事件
    await this.messageBus.publish(SystemTopics.APPROVAL_REQUESTED, {
      version: "1.0",
      messageId: "",
      correlationId: full.instanceId,
      traceId: full.instanceId,
      sourceAgent: "approval-gateway",
      topic: SystemTopics.APPROVAL_REQUESTED,
      type: MessageType.APPROVAL,
      payload: full,
      timestamp: full.createdAt,
    } satisfies Envelope<ApprovalRequest>);

    this.emit("approval:requested", full);

    return full;
  }

  /**
   * 处理用户的审批操作
   */
  async resolveApproval(
    approvalId: string,
    action: ApprovalAction,
    comment?: string
  ): Promise<ApprovalResult> {
    const request = this.pending.get(approvalId);
    if (!request) {
      throw new Error(`审批请求不存在: "${approvalId}"`);
    }

    // 清除超时定时器
    const timer = this.timers.get(approvalId);
    if (timer) {
      clearTimeout(timer);
      this.timers.delete(approvalId);
    }

    const result: ApprovalResult = {
      approvalId,
      action,
      comment,
      respondedAt: Date.now(),
    };

    this.pending.delete(approvalId);
    this.resolved.set(approvalId, result);

    // 发布审批结果事件
    await this.messageBus.publish(SystemTopics.APPROVAL_RESOLVED, {
      version: "1.0",
      messageId: "",
      correlationId: request.instanceId,
      traceId: request.instanceId,
      sourceAgent: "approval-gateway",
      topic: SystemTopics.APPROVAL_RESOLVED,
      type: MessageType.EVENT,
      payload: result,
      timestamp: result.respondedAt,
    } satisfies Envelope<ApprovalResult>);

    this.emit("approval:resolved", result);

    return result;
  }

  /**
   * 获取待处理审批列表（Dashboard 用）
   */
  getPendingApprovals(): ApprovalRequest[] {
    return Array.from(this.pending.values());
  }

  /**
   * 获取审批历史
   */
  getResolvedApprovals(): ApprovalResult[] {
    return Array.from(this.resolved.values());
  }

  /**
   * 获取指定工作流的待处理审批
   */
  getPendingForWorkflow(instanceId: string): ApprovalRequest[] {
    return Array.from(this.pending.values()).filter(
      (r) => r.instanceId === instanceId
    );
  }

  /**
   * 取消指定工作流的所有审批
   */
  cancelForWorkflow(instanceId: string): void {
    for (const [id, request] of this.pending) {
      if (request.instanceId === instanceId) {
        const timer = this.timers.get(id);
        if (timer) clearTimeout(timer);
        this.timers.delete(id);
        this.pending.delete(id);
      }
    }
  }

  /**
   * 超时处理
   */
  private handleTimeout(approvalId: string): void {
    const request = this.pending.get(approvalId);
    if (!request) return;

    // 默认超时动作：REJECT
    const timeoutAction = ApprovalAction.REJECT;

    this.timers.delete(approvalId);
    this.emit("approval:timeout", request);

    // 自动按超时策略处理
    this.resolveApproval(approvalId, timeoutAction, "审批超时，自动拒绝").catch(
      (err) => console.error("[ApprovalGateway] 超时处理失败:", err)
    );
  }

  /**
   * 关闭网关
   */
  async shutdown(): Promise<void> {
    for (const timer of this.timers.values()) {
      clearTimeout(timer);
    }
    this.timers.clear();
    this.pending.clear();
    this.resolved.clear();
  }
}
