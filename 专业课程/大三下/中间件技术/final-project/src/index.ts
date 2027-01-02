// ============================================================================
// Agent Harness — 系统入口
// ============================================================================
// 启动顺序：
// 1. 创建消息总线 (InMemoryBus)
// 2. 创建核心服务 (Registry, ApprovalGateway, Reliability)
// 3. 创建编排器 (Scheduler)
// 4. 启动 Agent Pool
// 5. 启动 API Server (REST + WebSocket)
// 6. 加载示例工作流并演示
// ============================================================================

import { readFileSync } from "fs";
import { resolve, dirname } from "path";
import { fileURLToPath } from "url";
import * as yaml from "js-yaml";

// Core
import { InMemoryBus } from "./core/message-bus/index.js";
import { ServiceRegistry } from "./core/registry/index.js";
import { ApprovalGateway } from "./core/approval/index.js";
import { Scheduler } from "./core/orchestrator/index.js";
import { IdempotencyStore, DeadLetterQueue } from "./core/reliability/index.js";
import { WorkflowDefinition } from "./core/types.js";

// Agents
import { SearchAgent } from "./agents/search-agent.js";
import { StyleAgent } from "./agents/style-agent.js";
import { CodeAgent } from "./agents/code-agent.js";
import { ReportAgent } from "./agents/report-agent.js";
import { SubmitAgent } from "./agents/submit-agent.js";

// Knowledge
import { FingerprintManager } from "./knowledge/fingerprint.js";
import { TemplateRepository } from "./knowledge/template-repo.js";

// API
import { createApiServer } from "./api/index.js";

// Config
import { DEFAULT_CONFIG } from "./config/defaults.js";

// ============================================================================
// Main
// ============================================================================

async function main() {
  console.log("=".repeat(60));
  console.log("  Agent Harness — 多 Agent 协作编排中间件");
  console.log("=".repeat(60));
  console.log();

  // ------------------------------------------------------------------
  // Phase 1: 创建基础设施
  // ------------------------------------------------------------------

  console.log("[Bootstrap] 初始化消息总线 (InMemoryBus)...");
  const messageBus = new InMemoryBus();

  console.log("[Bootstrap] 初始化服务注册中心...");
  const registry = new ServiceRegistry(messageBus);
  registry.startHealthCheck();

  console.log("[Bootstrap] 初始化审批网关...");
  const approvalGateway = new ApprovalGateway(messageBus);

  console.log("[Bootstrap] 初始化幂等性存储 & 死信队列...");
  const idempotencyStore = new IdempotencyStore();
  idempotencyStore.startCleanup();
  const deadLetterQueue = new DeadLetterQueue(1000);

  console.log("[Bootstrap] 初始化知识库...");
  const fingerprintManager = new FingerprintManager();
  const templateRepo = new TemplateRepository();

  // 预置示例模板
  templateRepo.add({
    name: "实验报告通用模板",
    type: "report",
    format: "markdown",
    content: `# {{title}}\n\n**课程**：{{course}}\n**日期**：{{date}}\n\n## 实验目的\n\n{{purpose}}\n\n## 实验原理\n\n{{theory}}\n\n## 实验步骤\n\n{{steps}}\n\n## 实验结果\n\n{{results}}\n\n## 思考题\n\n{{reflection}}`,
    variables: [
      "title",
      "course",
      "date",
      "purpose",
      "theory",
      "steps",
      "results",
      "reflection",
    ],
    userId: "student-001",
    courseId: "middleware-2026",
  });

  // ------------------------------------------------------------------
  // Phase 2: 创建编排器
  // ------------------------------------------------------------------

  console.log("[Bootstrap] 初始化工作流调度器...");
  const scheduler = new Scheduler(messageBus, registry, approvalGateway);

  // 订阅 Agent 完成事件（Agent → Scheduler 反馈）
  await messageBus.subscribe("task.*.*.completed", async (envelope) => {
    const { nodeId, output } = envelope.payload as {
      nodeId: string;
      output: Record<string, unknown>;
    };
    await scheduler.onNodeCompleted(
      envelope.correlationId,
      nodeId,
      output
    );
  });

  // 订阅 Agent 失败事件
  await messageBus.subscribe("task.*.*.failed", async (envelope) => {
    const { nodeId, error } = envelope.payload as {
      nodeId: string;
      error: string;
    };
    await scheduler.onNodeFailed(envelope.correlationId, nodeId, error);

    // 推入死信队列
    deadLetterQueue.push(envelope, error, envelope.correlationId, nodeId);
  });

  // 监听 Scheduler 事件
  scheduler.on(
    "node:state-change",
    (instanceId, nodeId, oldState, newState) => {
      console.log(
        `  [Scheduler] 节点 ${nodeId}: ${oldState} → ${newState} (workflow: ${instanceId.slice(0, 8)}...)`
      );
    }
  );
  scheduler.on(
    "workflow:completed",
    (instance) => {
      console.log(
        `\n✅ 工作流 "${instance.workflowName}" (${instance.instanceId.slice(0, 8)}...) 已完成！\n`
      );
    }
  );
  scheduler.on("workflow:failed", (instance, error) => {
    console.error(
      `\n❌ 工作流 "${instance.workflowName}" 失败: ${error.message}\n`
    );
  });

  // ------------------------------------------------------------------
  // Phase 3: 启动 Agent Pool
  // ------------------------------------------------------------------

  console.log("[Bootstrap] 启动 Agent Pool...");
  const agents = [
    new SearchAgent(messageBus, registry),
    new StyleAgent(messageBus, registry),
    new CodeAgent(messageBus, registry),
    new ReportAgent(messageBus, registry),
    new SubmitAgent(messageBus, registry),
  ];

  for (const agent of agents) {
    await agent.start();
  }
  console.log(`  已启动 ${agents.length} 个 Agent`);
  console.log(
    `  能力: ${registry.getCapabilities().join(", ")}`
  );

  // ------------------------------------------------------------------
  // Phase 4: 启动 API Server
  // ------------------------------------------------------------------

  console.log("[Bootstrap] 启动 API Server...");
  const httpServer = createApiServer(
    scheduler,
    registry,
    approvalGateway,
    templateRepo,
    fingerprintManager
  );

  const PORT = process.env.PORT
    ? parseInt(process.env.PORT, 10)
    : DEFAULT_CONFIG.port;

  httpServer.listen(PORT, () => {
    console.log();
    console.log("=".repeat(60));
    console.log(`  🚀 Agent Harness 已启动`);
    console.log(`  HTTP API:  http://localhost:${PORT}/api`);
    console.log(`  WebSocket: ws://localhost:${PORT}/ws`);
    console.log(`  Dashboard: http://localhost:${PORT}`);
    console.log("=".repeat(60));
    console.log();
    console.log("  可用 API 端点:");
    console.log(`    POST /api/workflows          — 提交工作流`);
    console.log(`    GET  /api/workflows          — 获取所有实例`);
    console.log(`    GET  /api/agents             — 获取 Agent 列表`);
    console.log(`    GET  /api/approvals/pending   — 待处理审批`);
    console.log(`    POST /api/approvals/:id/resolve — 审批操作`);
    console.log(`    GET  /api/health              — 健康检查`);
    console.log();
  });

  // ------------------------------------------------------------------
  // Phase 5: 自动加载示例工作流 (演示用)
  // ------------------------------------------------------------------

  // 延迟 2 秒后自动提交示例工作流（确保一切就绪）
  setTimeout(async () => {
    try {
      const __dirname = dirname(fileURLToPath(import.meta.url));
      const yamlPath = resolve(
        __dirname,
        "config/workflow-defs/exp4-kv-store.yaml"
      );
      const yamlContent = readFileSync(yamlPath, "utf-8");
      const workflow = yaml.load(yamlContent) as WorkflowDefinition;

      console.log(
        `\n[Demon] 自动提交示例工作流: "${workflow.name}"...\n`
      );
      const instance = await scheduler.submit(workflow);
      console.log(
        `[Demon] 工作流实例: ${instance.instanceId}\n`
      );
    } catch (error) {
      const msg =
        error instanceof Error ? error.message : String(error);
      console.warn(`[Demon] 示例工作流加载失败: ${msg}`);
    }
  }, 2000);

  // ------------------------------------------------------------------
  // Graceful Shutdown
  // ------------------------------------------------------------------

  const shutdown = async () => {
    console.log("\n[Shutdown] 正在关闭系统...");

    // 停止 Agent
    for (const agent of agents) {
      await agent.stop();
    }

    // 停止核心服务
    registry.stopHealthCheck();
    idempotencyStore.stopCleanup();
    await approvalGateway.shutdown();
    await messageBus.shutdown();

    console.log("[Shutdown] 系统已关闭");
    process.exit(0);
  };

  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
}

main().catch((err) => {
  console.error("Fatal error:", err);
  process.exit(1);
});
