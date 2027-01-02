// ============================================================================
// Dead Letter Queue — 死信队列
// ============================================================================
// 体现中间件概念：死信队列（DLQ）、故障隔离
// 失败任务不阻塞正常流程，隔离到 DLQ 等待人工排查
// ============================================================================

import { Envelope } from "../types.js";

/** 死信记录 */
export interface DeadLetterRecord {
  id: string;
  /** 原始消息 */
  envelope: Envelope;
  /** 失败原因 */
  error: string;
  /** 失败时间 */
  failedAt: number;
  /** 重试次数 */
  retryCount: number;
  /** 源工作流实例 */
  instanceId: string;
  /** 源节点 */
  nodeId?: string;
  /** 状态 */
  status: "pending" | "retrying" | "resolved" | "discarded";
}

/**
 * 死信队列
 *
 * 作用：
 * - 隔离失败任务，防止影响正常流程
 * - 保留失败上下文，支持人工排查后重新入队
 * - 可观测：Dashboard 可展示 DLQ 状态
 */
export class DeadLetterQueue {
  private queue: DeadLetterRecord[] = [];
  private maxSize: number;

  constructor(maxSize: number = 1000) {
    this.maxSize = maxSize;
  }

  /**
   * 将失败消息推入死信队列
   */
  push(
    envelope: Envelope,
    error: string,
    instanceId: string,
    nodeId?: string
  ): DeadLetterRecord {
    const record: DeadLetterRecord = {
      id: envelope.messageId,
      envelope,
      error,
      failedAt: Date.now(),
      retryCount: envelope.retryCount || 0,
      instanceId,
      nodeId,
      status: "pending",
    };

    // FIFO：超出容量时丢弃最旧的
    if (this.queue.length >= this.maxSize) {
      const removed = this.queue.shift();
      if (removed) {
        removed.status = "discarded";
        console.warn(
          `[DLQ] 队列已满，丢弃最旧记录: ${removed.id}`
        );
      }
    }

    this.queue.push(record);
    return record;
  }

  /**
   * 获取所有死信记录
   */
  getAll(): DeadLetterRecord[] {
    return [...this.queue];
  }

  /**
   * 获取待处理死信
   */
  getPending(): DeadLetterRecord[] {
    return this.queue.filter((r) => r.status === "pending");
  }

  /**
   * 获取指定工作流的死信
   */
  getByWorkflow(instanceId: string): DeadLetterRecord[] {
    return this.queue.filter((r) => r.instanceId === instanceId);
  }

  /**
   * 标记死信为已处理
   */
  resolve(messageId: string): void {
    const record = this.queue.find((r) => r.id === messageId);
    if (record) {
      record.status = "resolved";
    }
  }

  /**
   * 重新入队（标记为 retrying，由外部逻辑重新发布到消息总线）
   */
  markRetrying(messageId: string): DeadLetterRecord | undefined {
    const record = this.queue.find((r) => r.id === messageId);
    if (record) {
      record.status = "retrying";
    }
    return record;
  }

  /**
   * 清除已处理/丢弃的记录
   */
  clean(): number {
    const before = this.queue.length;
    this.queue = this.queue.filter(
      (r) => r.status === "pending" || r.status === "retrying"
    );
    return before - this.queue.length;
  }

  /**
   * 队列大小
   */
  get size(): number {
    return this.queue.length;
  }

  /**
   * 待处理数量
   */
  get pendingCount(): number {
    return this.queue.filter((r) => r.status === "pending").length;
  }
}
