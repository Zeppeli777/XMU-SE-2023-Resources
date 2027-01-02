// ============================================================================
// Style Agent — 风格分析 Agent
// ============================================================================
// 能力：style
// 职责：从知识库检索用户历史风格，生成风格指纹 + 匹配模板
// ============================================================================

import { BaseAgent, AgentConfig } from "./base-agent.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";

const STYLE_AGENT_CONFIG: AgentConfig = {
  name: "StyleAgent",
  capabilities: ["style", "analyze"],
  heartbeatInterval: 10_000,
  metadata: { description: "风格分析Agent：检索历史风格 + 解析实验要求" },
};

/**
 * 风格分析 Agent
 *
 * 同时提供两个能力：
 * - style：从知识库检索用户风格，生成风格指纹
 * - analyze：解析实验要求，拆解子任务，匹配最佳模板
 */
export class StyleAgent extends BaseAgent {
  constructor(messageBus: MessageBus, registry: ServiceRegistry) {
    super(STYLE_AGENT_CONFIG, messageBus, registry);
  }

  protected async execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { capability } = context;

    switch (capability) {
      case "style":
        return this.analyzeStyle(context);
      case "analyze":
        return this.analyzeRequirement(context);
      default:
        throw new Error(`StyleAgent 不支持的能力: ${capability}`);
    }
  }

  /**
   * 风格分析：检索历史作业 → 生成风格指纹
   */
  private async analyzeStyle(
    _context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    console.log("[StyleAgent] 开始分析用户风格...");

    await this.delay(400);

    // MVP：返回预设的风格指纹
    // 增强阶段：从 Knowledge Base 向量检索 + 实际分析
    const fingerprint = {
      userId: "student-001",
      updatedAt: Date.now(),
      codeStyle: {
        indentType: "space" as const,
        indentSize: 2,
        quoteStyle: "double" as const,
        commentStyle: "JSDoc" as const,
        namingConvention: "camelCase" as const,
        errorHandling: "try-catch" as const,
        preferTypes: true,
      },
      reportStyle: {
        chapterOrder: [
          "实验目的",
          "实验原理",
          "实验步骤",
          "实验结果",
          "思考题",
        ],
        tablePreferred: true,
        diagramTool: "mermaid" as const,
        codeBlockLanguage: "typescript",
        thinkingTone: "detailed" as const,
        preferBulletPoints: true,
        avgSectionLength: 350,
      },
      templateRefs: {
        experimentReport: "template-exp-report-001",
        codeHeader: "template-code-header-001",
        readme: "template-readme-001",
      },
    };

    console.log("[StyleAgent] 风格指纹提取完成");
    return {
      fingerprint,
      matchedTemplates: [
        {
          id: "template-exp-report-001",
          name: "实验报告通用模板",
          similarity: 0.92,
        },
        {
          id: "template-code-header-001",
          name: "代码文件头模板",
          similarity: 0.95,
        },
      ],
    };
  }

  /**
   * 实验要求分析：解析结构 → 拆解子任务 → 匹配模板
   */
  private async analyzeRequirement(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { workflowContext } = context;
    const requirement =
      (workflowContext["search"] as Record<string, unknown>)
        ?.requirement || {};
    const styleData = workflowContext["style"] || {};

    console.log("[StyleAgent] 开始分析实验要求...");

    await this.delay(300);

    const req = requirement as Record<string, unknown>;
    const style = (styleData as Record<string, unknown>)?.fingerprint as Record<string, unknown> || {};
    const reportStyle = (style?.reportStyle as Record<string, unknown>) || {};

    return {
      courseId: "middleware-2026",
      experimentNumber: 4,
      subtasks: (req.tasks as string[]) || [],
      estimatedComplexity: "medium",
      estimatedTime: "2-3小时",
      matchedTemplate: "template-exp-report-001",
      suggestedChapterOrder:
        (reportStyle.chapterOrder as string[]) || [
          "实验目的",
          "实验原理",
          "实验步骤",
          "实验结果",
          "思考题",
        ],
      // 标注哪些章节可以复用历史内容
      reusableSections: [
        { section: "实验原理", similarity: 0.85, basedOn: "exp3" },
        { section: "思考题", similarity: 0.72, basedOn: "exp2" },
      ],
    };
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}
