// ============================================================================
// Submit Agent — 作业提交 Agent
// ============================================================================
// 能力：submit
// 职责：对接课程平台（Canvas / 超星 / 其他），提交作业
// ============================================================================

import { BaseAgent, AgentConfig } from "./base-agent.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";

const SUBMIT_AGENT_CONFIG: AgentConfig = {
  name: "SubmitAgent",
  capabilities: ["submit"],
  heartbeatInterval: 10_000,
  metadata: { description: "作业提交Agent：对接课程平台提交作业" },
};

export interface SubmitResult {
  platform: string;
  submissionId?: string;
  status: "success" | "failed" | "pending_manual";
  submittedAt: string;
  details: string;
}

/**
 * 作业提交 Agent
 *
 * MVP 阶段：模拟提交操作
 * 增强阶段：真实对接 Canvas API / Puppeteer 自动化填写表单
 */
export class SubmitAgent extends BaseAgent {
  constructor(messageBus: MessageBus, registry: ServiceRegistry) {
    super(SUBMIT_AGENT_CONFIG, messageBus, registry);
  }

  protected async execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { workflowContext } = context;

    // 汇聚所有前置节点的输出
    const report =
      (workflowContext["report"] as Record<string, unknown>) || {};
    const codeFiles =
      (workflowContext["codegen"] as Record<string, unknown>)?.files || [];
    const testResult =
      (workflowContext["execute"] as Record<string, unknown>) || {};

    console.log("[SubmitAgent] 开始提交作业...");

    // MVP：模拟提交（增强阶段：真实平台对接）
    await this.delay(800);

    // 模拟可能的提交结果
    const submitResult: SubmitResult = {
      platform: "Canvas (模拟)",
      submissionId: `sub_${Date.now()}`,
      status: "success",
      submittedAt: new Date().toISOString(),
      details: `已提交：实验报告 (${(report as Record<string, string>).format || "markdown"}格式) + 源代码 (${(codeFiles as Record<string, unknown>[]).length} 个文件) + 测试结果 (${(testResult as Record<string, unknown>).passedTests || 0}/${(testResult as Record<string, unknown>).totalTests || 0} 通过)`,
    };

    console.log(
      `[SubmitAgent] 提交${submitResult.status === "success" ? "成功" : "失败"}: ${submitResult.submissionId}`
    );

    return {
      ...submitResult,
      files: {
        report: (report as Record<string, unknown>).report,
        code: codeFiles,
        testResult,
      },
    };
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}
