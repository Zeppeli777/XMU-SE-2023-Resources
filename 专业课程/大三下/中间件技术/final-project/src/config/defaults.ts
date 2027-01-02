// ============================================================================
// Default Configuration — 系统默认配置
// ============================================================================

/** 系统默认配置 */
export const DEFAULT_CONFIG = {
  /** HTTP 服务端口 */
  port: 3000,
  /** WebSocket 路径 */
  wsPath: "/ws",
  /** Agent 心跳间隔 (ms) */
  agentHeartbeatInterval: 10_000,
  /** 工作流默认重试次数 */
  defaultMaxRetries: 3,
  /** 工作流默认超时 (ms) — 1 小时 */
  defaultTimeout: 3_600_000,
  /** 审批默认超时 (ms) — 10 分钟 */
  defaultApprovalTimeout: 600_000,
  /** 健康检查间隔 (ms) */
  healthCheckInterval: 10_000,
  /** 消息总线类型 */
  busType: "memory" as "memory" | "nats",
  /** NATS 服务器地址（仅 busType=nats 时使用） */
  natsUrl: "nats://localhost:4222",
} as const;
