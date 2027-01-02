// ============================================================================
// Core Module — 中间件核心导出
// ============================================================================

// Types
export * from "./types.js";

// Message Bus
export { MessageBus, InMemoryBus } from "./message-bus/index.js";

// Orchestrator
export {
  DagEngine,
  WorkflowStateMachine,
  Scheduler,
} from "./orchestrator/index.js";
export type { SchedulerEvents } from "./orchestrator/index.js";

// Service Registry
export { ServiceRegistry } from "./registry/index.js";

// Approval Gateway
export { ApprovalGateway } from "./approval/index.js";
export type { ApprovalGatewayEvents } from "./approval/index.js";

// Reliability
export {
  withRetry,
  calculateDelay,
  DEFAULT_RETRY_CONFIG,
  IdempotencyStore,
  DeadLetterQueue,
} from "./reliability/index.js";
export type { RetryConfig, DeadLetterRecord } from "./reliability/index.js";
