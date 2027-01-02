// ============================================================================
// Service Registry — 服务注册与发现
// ============================================================================
// 体现中间件概念：服务注册/发现、能力路由、健康检查
// Agent 热插拔：新 Agent 注册后立即参与调度
// ============================================================================

import { v4 as uuid } from "uuid";
import { AgentRecord, AgentStatus, SystemTopics } from "../types.js";
import { MessageBus } from "../message-bus/bus.js";
import { Envelope, MessageType } from "../types.js";

/** 心跳超时阈值 (ms) */
const HEARTBEAT_TIMEOUT = 30_000;

/** 心跳检查间隔 (ms) */
const HEALTH_CHECK_INTERVAL = 10_000;

/**
 * 服务注册中心
 *
 * 职责：
 * - Agent 注册 / 注销
 * - 按能力（capability）路由查找
 * - 心跳 + 健康检查，自动标记离线
 * - Agent 上线/下线事件通知
 */
export class ServiceRegistry {
  private agents: Map<string, AgentRecord> = new Map();
  private healthCheckTimer?: NodeJS.Timeout;

  constructor(private messageBus: MessageBus) {}

  /**
   * 注册 Agent
   */
  async register(record: Omit<AgentRecord, "id" | "registeredAt" | "lastHeartbeat">): Promise<AgentRecord> {
    const id = uuid();
    const now = Date.now();

    const full: AgentRecord = {
      ...record,
      id,
      registeredAt: now,
      lastHeartbeat: now,
    };

    this.agents.set(id, full);

    // 发布注册事件
    await this.messageBus.publish(SystemTopics.AGENT_REGISTERED, {
      version: "1.0",
      messageId: "",
      correlationId: id,
      traceId: id,
      sourceAgent: "registry",
      topic: SystemTopics.AGENT_REGISTERED,
      type: MessageType.EVENT,
      payload: full,
      timestamp: now,
    } satisfies Envelope<AgentRecord>);

    return full;
  }

  /**
   * 注销 Agent
   */
  async deregister(agentId: string): Promise<void> {
    const agent = this.agents.get(agentId);
    if (!agent) return;

    this.agents.delete(agentId);

    await this.messageBus.publish(SystemTopics.AGENT_DEREGISTERED, {
      version: "1.0",
      messageId: "",
      correlationId: agentId,
      traceId: agentId,
      sourceAgent: "registry",
      topic: SystemTopics.AGENT_DEREGISTERED,
      type: MessageType.EVENT,
      payload: { agentId, capabilities: agent.capabilities },
      timestamp: Date.now(),
    } satisfies Envelope);
  }

  /**
   * 获取所有 Agent
   */
  getAll(): AgentRecord[] {
    return Array.from(this.agents.values());
  }

  /**
   * 获取在线 Agent
   */
  getOnline(): AgentRecord[] {
    return Array.from(this.agents.values()).filter(
      (a) => a.status === AgentStatus.ONLINE || a.status === AgentStatus.BUSY
    );
  }

  /**
   * 获取离线 Agent
   */
  getOffline(): AgentRecord[] {
    return Array.from(this.agents.values()).filter(
      (a) => a.status === AgentStatus.OFFLINE
    );
  }

  /**
   * 获取已注册的能力列表（用于 Dashboard 展示）
   */
  getCapabilities(): string[] {
    const caps = new Set<string>();
    for (const agent of this.agents.values()) {
      for (const c of agent.capabilities) {
        caps.add(c);
      }
    }
    return Array.from(caps);
  }

  /**
   * 处理心跳
   */
  async heartbeat(agentId: string): Promise<void> {
    const agent = this.agents.get(agentId);
    if (!agent) throw new Error(`Agent "${agentId}" 未注册`);

    agent.lastHeartbeat = Date.now();

    // 如果之前离线，恢复为在线
    if (agent.status === AgentStatus.OFFLINE) {
      agent.status = AgentStatus.ONLINE;
    }
  }

  /**
   * 按能力查找 Agent
   */
  async findByCapability(capability: string): Promise<AgentRecord[]> {
    return Array.from(this.agents.values()).filter(
      (a) =>
        a.capabilities.includes(capability) &&
        a.status !== AgentStatus.OFFLINE
    );
  }

  /**
   * 更新 Agent 状态
   */
  updateStatus(agentId: string, status: AgentStatus): void {
    const agent = this.agents.get(agentId);
    if (agent) {
      agent.status = status;
    }
  }

  /**
   * 启动健康检查定时器
   */
  startHealthCheck(): void {
    if (this.healthCheckTimer) return;

    this.healthCheckTimer = setInterval(() => {
      const now = Date.now();
      for (const [id, agent] of this.agents) {
        if (
          agent.status !== AgentStatus.OFFLINE &&
          now - agent.lastHeartbeat > HEARTBEAT_TIMEOUT
        ) {
          agent.status = AgentStatus.OFFLINE;
          this.messageBus
            .publish(SystemTopics.AGENT_OFFLINE, {
              version: "1.0",
              messageId: "",
              correlationId: id,
              traceId: id,
              sourceAgent: "registry",
              topic: SystemTopics.AGENT_OFFLINE,
              type: MessageType.EVENT,
              payload: { agentId: id, lastHeartbeat: agent.lastHeartbeat },
              timestamp: now,
            } satisfies Envelope)
            .catch((err) =>
              console.error("[Registry] 发布离线事件失败:", err)
            );
        }
      }
    }, HEALTH_CHECK_INTERVAL);
  }

  /**
   * 停止健康检查
   */
  stopHealthCheck(): void {
    if (this.healthCheckTimer) {
      clearInterval(this.healthCheckTimer);
      this.healthCheckTimer = undefined;
    }
  }

  /**
   * 关闭注册中心
   */
  async shutdown(): Promise<void> {
    this.stopHealthCheck();
    this.agents.clear();
  }
}
