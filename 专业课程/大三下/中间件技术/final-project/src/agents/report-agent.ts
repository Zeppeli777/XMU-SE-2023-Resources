// ============================================================================
// Report Agent — 报告生成 Agent
// ============================================================================
// 能力：report
// 职责：按用户风格 + 模板生成实验报告
// ============================================================================

import { BaseAgent, AgentConfig } from "./base-agent.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";

const REPORT_AGENT_CONFIG: AgentConfig = {
  name: "ReportAgent",
  capabilities: ["report"],
  heartbeatInterval: 10_000,
  metadata: { description: "报告生成Agent：按风格生成实验报告" },
};

/**
 * 报告生成 Agent
 *
 * 核心逻辑：
 * 1. 从 workflowContext 获取实验要求 + 代码 + 执行结果 + 风格指纹
 * 2. 匹配用户的历史报告模板
 * 3. 按用户风格（章节顺序、排版偏好、语气）生成报告
 */
export class ReportAgent extends BaseAgent {
  constructor(messageBus: MessageBus, registry: ServiceRegistry) {
    super(REPORT_AGENT_CONFIG, messageBus, registry);
  }

  protected async execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { workflowContext } = context;

    // 从上下文汇聚所有前置节点的输出
    const requirement =
      (workflowContext["search"] as Record<string, unknown>)
        ?.requirement || {};
    const codeFiles =
      (workflowContext["codegen"] as Record<string, unknown>)?.files || [];
    const testResult =
      (workflowContext["execute"] as Record<string, unknown>) || {};
    const styleFingerprint =
      (workflowContext["style"] as Record<string, unknown>) || {};

    console.log("[ReportAgent] 开始生成实验报告...");

    // 提取风格偏好
    const reportStyle = (styleFingerprint as Record<string, Record<string, unknown>>)?.reportStyle || {};
    const chapterOrder: string[] =
      (reportStyle.chapterOrder as string[]) || [
        "实验目的",
        "实验原理",
        "实验步骤",
        "实验结果",
        "思考题",
      ];
    const preferTable: boolean =
      (reportStyle.preferTable as boolean) ?? true;
    const tone: string =
      (reportStyle.thinkingTone as string) || "detailed";

    const sectionStyle: { preferTable: boolean; tone: string } = {
      preferTable,
      tone,
    };

    // 按章节顺序生成报告
    const sections = chapterOrder.map((chapter) =>
      this.generateSection(
        chapter,
        requirement as Record<string, unknown>,
        codeFiles as Record<string, unknown>[],
        testResult as Record<string, unknown>,
        sectionStyle
      )
    );

    // 组装完整报告
    const report = this.assembleReport(
      requirement as Record<string, string>,
      sections
    );

    // 模拟生成延迟
    await this.delay(600);

    console.log("[ReportAgent] 报告生成完成");

    return {
      report,
      format: "markdown",
      chapterCount: sections.length,
      generatedAt: new Date().toISOString(),
    };
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  private generateSection(
    chapter: string,
    requirement: Record<string, unknown>,
    codeFiles: Record<string, unknown>[],
    testResult: Record<string, unknown>,
    style: { preferTable: boolean; tone: string }
  ): string {
    const toneLabel = style.tone === "academic" ? "严谨" : "详细";

    switch (chapter) {
      case "实验目的":
        return `## 实验目的\n\n本实验旨在${(requirement.description as string) || "理解和掌握相关技术原理"}。通过本次实验，达到以下目标：\n\n${((requirement.tasks as string[]) || []).map((t: string) => `- ${t}`).join("\n")}`;

      case "实验原理":
        return `## 实验原理\n\n本实验涉及的核心概念和原理如下：\n\n（基于实验要求自动填充的${toneLabel}原理说明）`;

      case "实验步骤":
        return (
          `## 实验步骤\n\n` +
          codeFiles
            .map(
              (f: Record<string, unknown>, i: number) =>
                `### 步骤 ${i + 1}：${f.path}\n\n\`\`\`${f.language}\n${f.content}\n\`\`\``
            )
            .join("\n\n")
        );

      case "实验结果":
        if (style.preferTable) {
          const tests = testResult.output as string[] || [];
          return (
            `## 实验结果\n\n` +
            `| 指标 | 结果 |\n|------|------|\n` +
            `| 测试通过率 | ${testResult.passedTests}/${testResult.totalTests} |\n` +
            `| 执行耗时 | ${testResult.executionTime}ms |\n` +
            `\n### 测试详情\n\n` +
            tests.map((t: string) => `- ${t}`).join("\n")
          );
        }
        return `## 实验结果\n\n执行测试 ${testResult.totalTests} 个，通过 ${testResult.passedTests} 个，耗时 ${testResult.executionTime}ms。`;

      case "思考题":
        return `## 思考题\n\n1. 基于本次实验的收获和反思\n2. 遇到的问题及解决方案\n3. 对相关技术的进一步思考\n\n（${
          style.tone === "academic" ? "以学术风格详细论述" : "详细作答"
        }）`;

      default:
        return `## ${chapter}\n\n（此章节内容根据历史模板自动填充）`;
    }
  }

  private assembleReport(
    requirement: Record<string, string>,
    sections: string[]
  ): string {
    const header = [
      `# ${requirement.title || "实验报告"}`,
      "",
      `**课程**：${requirement.course || "中间件技术"}`,
      `**截止日期**：${requirement.dueDate || "待定"}`,
      `**自动生成时间**：${new Date().toISOString()}`,
      "",
      "---",
      "",
    ].join("\n");

    return header + sections.join("\n\n---\n\n");
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}
