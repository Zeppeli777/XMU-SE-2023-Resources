// ============================================================================
// Dashboard WebSocket Handler — 实时状态推送
// ============================================================================
// 体现中间件概念：可观测性（实时事件推送到可视化面板）
// 通过 WebSocket 向前端推送工作流/节点/Agent/审批的实时变更
// ============================================================================

import { Server as HttpServer } from "http";
import { WebSocketServer, WebSocket } from "ws";
import {
  NodeState,
  WorkflowState,
  ApprovalRequest,
  ApprovalResult,
  WorkflowInstance,
} from "../../core/types.js";
import { Scheduler } from "../../core/orchestrator/scheduler.js";
import { ServiceRegistry } from "../../core/registry/registry.js";
import { ApprovalGateway } from "../../core/approval/gateway.js";

/** WebSocket 消息类型（推送到 Dashboard） */
export enum WsMessageType {
  // 工作流
  WORKFLOW_STATE = "workflow:state",
  WORKFLOW_COMPLETED = "workflow:completed",
  WORKFLOW_FAILED = "workflow:failed",
  // 节点
  NODE_STATE = "node:state",
  // Agent
  AGENT_ONLINE = "agent:online",
  AGENT_OFFLINE = "agent:offline",
  // 审批
  APPROVAL_REQUESTED = "approval:requested",
  APPROVAL_RESOLVED = "approval:resolved",
  // 系统
  SYSTEM_STATUS = "system:status",
}

/** WebSocket 推送消息格式 */
interface WsMessage {
  type: WsMessageType;
  data: unknown;
  timestamp: number;
}

/**
 * Dashboard WebSocket 管理器
 *
 * 职责：
 * - 维护前端 Dashboard 的 WebSocket 连接池
 * - 监听 Scheduler / Registry / ApprovalGateway 事件
 * - 将事件实时推送到所有连接的 Dashboard
 */
export class DashboardWebSocket {
  private wss: WebSocketServer;
  private clients: Set<WebSocket> = new Set();

  constructor(
    httpServer: HttpServer,
    private scheduler: Scheduler,
    private registry: ServiceRegistry,
    private approvalGateway: ApprovalGateway
  ) {
    this.wss = new WebSocketServer({ server: httpServer, path: "/ws" });

    this.wss.on("connection", (ws) => {
      this.clients.add(ws);
      console.log(
        `[WS] Dashboard 已连接 (活跃: ${this.clients.size})`
      );

      // 发送当前系统状态快照
      this.sendSystemStatus(ws);

      ws.on("close", () => {
        this.clients.delete(ws);
        console.log(
          `[WS] Dashboard 已断开 (活跃: ${this.clients.size})`
        );
      });

      ws.on("error", (err) => {
        console.error("[WS] 连接错误:", err.message);
        this.clients.delete(ws);
      });
    });

    // 绑定事件监听
    this.bindSchedulerEvents();
    this.bindApprovalEvents();
    this.startAgentStatusPolling();

    console.log("[WS] Dashboard WebSocket 已启动 (path: /ws)");
  }

  // ------------------------------------------------------------------
  // Broadcasting
  // ------------------------------------------------------------------

  /** 向所有连接的 Dashboard 广播消息 */
  broadcast(type: WsMessageType, data: unknown): void {
    const message: WsMessage = {
      type,
      data,
      timestamp: Date.now(),
    };
    const json = JSON.stringify(message);

    for (const client of this.clients) {
      if (client.readyState === WebSocket.OPEN) {
        client.send(json);
      }
    }
  }

  /** 向单个客户端发送消息 */
  private send(ws: WebSocket, type: WsMessageType, data: unknown): void {
    if (ws.readyState === WebSocket.OPEN) {
      ws.send(
        JSON.stringify({
          type,
          data,
          timestamp: Date.now(),
        })
      );
    }
  }

  // ------------------------------------------------------------------
  // Event Bindings
  // ------------------------------------------------------------------

  private bindSchedulerEvents(): void {
    // 节点状态变更 → Dashboard
    this.scheduler.on(
      "node:state-change",
      (
        instanceId: string,
        nodeId: string,
        oldState: NodeState,
        newState: NodeState
      ) => {
        this.broadcast(WsMessageType.NODE_STATE, {
          instanceId,
          nodeId,
          oldState,
          newState,
        });
      }
    );

    // 工作流状态变更
    this.scheduler.on(
      "workflow:state-change",
      (
        instanceId: string,
        oldState: WorkflowState,
        newState: WorkflowState
      ) => {
        this.broadcast(WsMessageType.WORKFLOW_STATE, {
          instanceId,
          oldState,
          newState,
        });
      }
    );

    // 工作流完成
    this.scheduler.on(
      "workflow:completed",
      (instance: WorkflowInstance) => {
        this.broadcast(WsMessageType.WORKFLOW_COMPLETED, {
          instanceId: instance.instanceId,
          workflowName: instance.workflowName,
          completedAt: instance.completedAt,
        });
      }
    );

    // 工作流失败
    this.scheduler.on(
      "workflow:failed",
      (instance: WorkflowInstance, error: Error) => {
        this.broadcast(WsMessageType.WORKFLOW_FAILED, {
          instanceId: instance.instanceId,
          workflowName: instance.workflowName,
          error: error.message,
        });
      }
    );
  }

  private bindApprovalEvents(): void {
    // 审批请求 → Dashboard
    this.approvalGateway.on(
      "approval:requested",
      (request: ApprovalRequest) => {
        this.broadcast(WsMessageType.APPROVAL_REQUESTED, request);
      }
    );

    // 审批结果 → Dashboard
    this.approvalGateway.on(
      "approval:resolved",
      (result: ApprovalResult) => {
        this.broadcast(WsMessageType.APPROVAL_RESOLVED, result);
      }
    );
  }

  /**
   * 定期推送 Agent 状态（健康检查轮询）
   */
  private startAgentStatusPolling(): void {
    setInterval(() => {
      const agents = this.registry.getAll();
      this.broadcast(WsMessageType.SYSTEM_STATUS, {
        agents: agents.map((a) => ({
          id: a.id,
          name: a.name,
          capabilities: a.capabilities,
          status: a.status,
          lastHeartbeat: a.lastHeartbeat,
        })),
        agentCount: agents.length,
        onlineCount: this.registry.getOnline().length,
        capabilities: this.registry.getCapabilities(),
      });
    }, 5000); // 每 5 秒推送一次
  }

  /**
   * 发送当前系统状态快照（新连接时）
   */
  private sendSystemStatus(ws: WebSocket): void {
    const agents = this.registry.getAll();
    const instances = this.scheduler.getAllInstances();
    const approvals = this.approvalGateway.getPendingApprovals();

    this.send(ws, WsMessageType.SYSTEM_STATUS, {
      agents: agents.map((a) => ({
        id: a.id,
        name: a.name,
        capabilities: a.capabilities,
        status: a.status,
      })),
      activeWorkflows: instances
        .filter((i) => i.state === "running" || i.state === "paused")
        .map((i) => ({
          instanceId: i.instanceId,
          workflowName: i.workflowName,
          state: i.state,
        })),
      pendingApprovals: approvals,
    });
  }

  /**
   * 关闭 WebSocket 服务
   */
  async shutdown(): Promise<void> {
    for (const client of this.clients) {
      client.close();
    }
    this.clients.clear();
    this.wss.close();
  }
}
