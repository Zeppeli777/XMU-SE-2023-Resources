// ============================================================================
// Base Agent — Agent 基类
// ============================================================================
// 所有 Agent 的抽象基类，提供：
// - 注册到 Service Registry
// - 心跳维持
// - 消息收发（通过 MessageBus）
// - 标准化的任务处理流程
// ============================================================================

import { v4 as uuid } from "uuid";
import {
  Envelope,
  MessageType,
  MessageHandler,
  NodeState,
  AgentStatus,
  taskTopic,
  SystemTopics,
} from "../core/types.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";
import { withRetry, DEFAULT_RETRY_CONFIG } from "../core/reliability/retry.js";

/** Agent 配置 */
export interface AgentConfig {
  name: string;
  capabilities: string[];
  /** 心跳间隔 (ms) */
  heartbeatInterval: number;
  /** 注册元数据 */
  metadata?: Record<string, unknown>;
}

/** Agent 生命周期状态 */
export enum AgentLifecycle {
  CREATED = "created",
  REGISTERED = "registered",
  RUNNING = "running",
  STOPPED = "stopped",
}

/**
 * Agent 基类
 *
 * 子类只需实现 execute() 方法，
 * 基类负责注册、心跳、消息路由、错误处理。
 */
export abstract class BaseAgent {
  readonly id: string;
  readonly config: AgentConfig;

  protected messageBus: MessageBus;
  protected registry: ServiceRegistry;
  protected lifecycle: AgentLifecycle = AgentLifecycle.CREATED;
  private heartbeatTimer?: NodeJS.Timeout;
  private subscriptions: string[] = [];

  constructor(
    config: AgentConfig,
    messageBus: MessageBus,
    registry: ServiceRegistry
  ) {
    this.id = uuid();
    this.config = config;
    this.messageBus = messageBus;
    this.registry = registry;
  }

  /**
   * 启动 Agent：注册 → 订阅任务 → 开始心跳
   */
  async start(): Promise<void> {
    // 1. 注册到 Service Registry
    await this.registry.register({
      name: this.config.name,
      capabilities: this.config.capabilities,
      endpoint: `agent://${this.id}`,
      status: AgentStatus.ONLINE,
      metadata: this.config.metadata,
    });

    this.lifecycle = AgentLifecycle.REGISTERED;

    // 2. 为每种能力订阅任务 Topic
    for (const cap of this.config.capabilities) {
      // 订阅所有以此能力为目标的任务
      const topic = `task.*.*.execute`;
      const sub = await this.messageBus.subscribe(
        topic,
        this.createHandler(cap)
      );
      this.subscriptions.push(sub.id);
    }

    // 3. 启动心跳
    this.startHeartbeat();
    this.lifecycle = AgentLifecycle.RUNNING;

    console.log(
      `[Agent] ${this.config.name} (${this.id}) 已启动，能力: ${this.config.capabilities.join(", ")}`
    );
  }

  /**
   * 停止 Agent：注销 → 取消订阅 → 停止心跳
   */
  async stop(): Promise<void> {
    this.stopHeartbeat();

    // 取消所有订阅
    for (const subId of this.subscriptions) {
      await this.messageBus.unsubscribe(subId);
    }
    this.subscriptions = [];

    // 注销
    await this.registry.deregister(this.id);
    this.lifecycle = AgentLifecycle.STOPPED;

    console.log(`[Agent] ${this.config.name} (${this.id}) 已停止`);
  }

  /**
   * Agent 核心执行逻辑（子类实现）
   *
   * @param context 节点执行上下文（由 Scheduler 传入）
   * @returns 执行结果
   */
  protected abstract execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>>;

  // ------------------------------------------------------------------
  // Protected Helpers
  // ------------------------------------------------------------------

  /**
   * 发布节点完成事件
   */
  protected async publishCompleted(
    instanceId: string,
    nodeId: string,
    output: Record<string, unknown>
  ): Promise<void> {
    const topic = taskTopic(instanceId, nodeId, "completed");
    await this.messageBus.publish(topic, {
      version: "1.0",
      messageId: uuid(),
      correlationId: instanceId,
      traceId: instanceId,
      sourceAgent: this.id,
      topic,
      type: MessageType.EVENT,
      payload: { nodeId, output },
      timestamp: Date.now(),
    } satisfies Envelope);
  }

  /**
   * 发布节点失败事件
   */
  protected async publishFailed(
    instanceId: string,
    nodeId: string,
    error: string
  ): Promise<void> {
    const topic = taskTopic(instanceId, nodeId, "failed");
    await this.messageBus.publish(topic, {
      version: "1.0",
      messageId: uuid(),
      correlationId: instanceId,
      traceId: instanceId,
      sourceAgent: this.id,
      topic,
      type: MessageType.EVENT,
      payload: { nodeId, error },
      timestamp: Date.now(),
    } satisfies Envelope);
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  /**
   * 创建消息处理器：根据目标能力过滤 + 带重试的执行
   */
  private createHandler(capability: string): MessageHandler {
    return async (envelope: Envelope) => {
      // 只处理目标是自己的能力
      if (envelope.targetAgent && envelope.targetAgent !== this.id) {
        return;
      }

      const context = envelope.payload as NodeExecutionContext;
      if (context.capability !== capability) return;

      // 更新状态为忙碌
      this.registry.updateStatus(this.id, AgentStatus.BUSY);

      try {
        // 带重试执行
        const output = await withRetry(
          () => this.execute(context),
          DEFAULT_RETRY_CONFIG,
          (attempt, error, delay) => {
            console.warn(
              `[Agent] ${this.config.name} 重试 ${attempt + 1}/${DEFAULT_RETRY_CONFIG.maxRetries}, 延迟 ${delay}ms: ${error.message}`
            );
          }
        );

        await this.publishCompleted(
          context.instanceId,
          context.nodeId,
          output
        );
      } catch (error) {
        const errMsg =
          error instanceof Error ? error.message : String(error);
        console.error(
          `[Agent] ${this.config.name} 执行失败: ${errMsg}`
        );
        await this.publishFailed(context.instanceId, context.nodeId, errMsg);
      } finally {
        // 恢复为在线
        this.registry.updateStatus(this.id, AgentStatus.ONLINE);
      }
    };
  }

  /**
   * 启动心跳定时器
   */
  private startHeartbeat(): void {
    this.heartbeatTimer = setInterval(async () => {
      try {
        await this.registry.heartbeat(this.id);
      } catch {
        // 心跳失败时尝试重新注册
        console.warn(
          `[Agent] ${this.config.name} 心跳失败，尝试重新注册...`
        );
      }
    }, this.config.heartbeatInterval);
  }

  /**
   * 停止心跳定时器
   */
  private stopHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = undefined;
    }
  }
}
