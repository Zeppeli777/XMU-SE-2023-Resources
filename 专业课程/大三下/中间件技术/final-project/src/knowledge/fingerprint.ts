// ============================================================================
// Style Fingerprint Manager — 风格指纹管理
// ============================================================================
// 体现中间件概念：内容路由（Content-Based Router）、自适应管道
// 从历史作业中提取用户风格并持续更新
// ============================================================================

import {
  StyleFingerprint,
  CodeStyleFingerprint,
  ReportStyleFingerprint,
} from "../core/types.js";

/** 默认代码风格（首次使用时的回退值） */
export const DEFAULT_CODE_STYLE: CodeStyleFingerprint = {
  indentType: "space",
  indentSize: 2,
  quoteStyle: "double",
  commentStyle: "JSDoc",
  namingConvention: "camelCase",
  errorHandling: "try-catch",
  preferTypes: true,
};

/** 默认报告风格 */
export const DEFAULT_REPORT_STYLE: ReportStyleFingerprint = {
  chapterOrder: [
    "实验目的",
    "实验原理",
    "实验步骤",
    "实验结果",
    "思考题",
  ],
  tablePreferred: true,
  diagramTool: "mermaid",
  codeBlockLanguage: "typescript",
  thinkingTone: "detailed",
  preferBulletPoints: true,
  avgSectionLength: 300,
};

/**
 * 风格指纹管理器
 *
 * 职责：
 * - 初始化新用户的默认指纹
 * - 从历史作品中提取/更新指纹
 * - 提供风格注入 Prompt（供 LLM Agent 使用）
 */
export class FingerprintManager {
  private fingerprints: Map<string, StyleFingerprint> = new Map();

  /**
   * 获取用户风格指纹（不存在则创建默认值）
   */
  get(userId: string): StyleFingerprint {
    if (!this.fingerprints.has(userId)) {
      this.fingerprints.set(userId, this.createDefault(userId));
    }
    return this.fingerprints.get(userId)!;
  }

  /**
   * 更新用户风格指纹
   * 使用加权平均逐步调整（避免单次作业大幅改变指纹）
   */
  update(
    userId: string,
    partial: Partial<StyleFingerprint>,
    weight: number = 0.3 // 新数据的权重
  ): StyleFingerprint {
    const current = this.get(userId);

    const updated: StyleFingerprint = {
      ...current,
      updatedAt: Date.now(),
      codeStyle: partial.codeStyle
        ? this.mergeCodeStyle(current.codeStyle, partial.codeStyle, weight)
        : current.codeStyle,
      reportStyle: partial.reportStyle
        ? this.mergeReportStyle(
            current.reportStyle,
            partial.reportStyle,
            weight
          )
        : current.reportStyle,
      templateRefs: {
        ...current.templateRefs,
        ...partial.templateRefs,
      },
    };

    this.fingerprints.set(userId, updated);
    return updated;
  }

  /**
   * 生成风格注入提示词（供代码生成 Agent 使用）
   */
  buildCodeStylePrompt(userId: string): string {
    const fp = this.get(userId);
    const cs = fp.codeStyle;

    return [
      `使用 ${cs.indentSize} ${cs.indentType === "space" ? "空格" : "Tab"} 缩进`,
      `使用 ${cs.quoteStyle === "double" ? "双引号" : "单引号"}`,
      `使用 ${cs.commentStyle} 风格的注释`,
      `命名规范使用 ${cs.namingConvention}`,
      `错误处理方式使用 ${cs.errorHandling}`,
      cs.preferTypes ? "倾向于显式类型标注" : "倾向于类型推断",
    ].join("；");
  }

  /**
   * 生成报告风格注入提示词
   */
  buildReportStylePrompt(userId: string): string {
    const fp = this.get(userId);
    const rs = fp.reportStyle;

    return [
      `报告章节顺序：${rs.chapterOrder.join(" → ")}`,
      rs.tablePreferred ? "倾向使用表格展示数据" : "倾向使用列表展示",
      rs.diagramTool !== "none"
        ? `使用 ${rs.diagramTool} 绘制图表`
        : "不使用图表",
      `代码块语言标注为 ${rs.codeBlockLanguage}`,
      `思考题回答风格：${rs.thinkingTone}`,
      rs.preferBulletPoints ? "倾向使用要点列表" : "倾向使用段落叙述",
    ].join("；");
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  private createDefault(userId: string): StyleFingerprint {
    return {
      userId,
      updatedAt: Date.now(),
      codeStyle: { ...DEFAULT_CODE_STYLE },
      reportStyle: { ...DEFAULT_REPORT_STYLE },
      templateRefs: {
        experimentReport: "",
        codeHeader: "",
        readme: "",
      },
    };
  }

  /**
   * 合并代码风格（加权平均）
   * 数值类型（indentSize）使用加权平均
   * 枚举类型使用多数投票（新值权重为 weight）
   */
  private mergeCodeStyle(
    current: CodeStyleFingerprint,
    incoming: Partial<CodeStyleFingerprint>,
    weight: number
  ): CodeStyleFingerprint {
    return {
      indentType:
        weight > 0.5 && incoming.indentType
          ? incoming.indentType
          : current.indentType,
      indentSize: incoming.indentSize
        ? Math.round(
            current.indentSize * (1 - weight) +
              incoming.indentSize * weight
          )
        : current.indentSize,
      quoteStyle:
        weight > 0.5 && incoming.quoteStyle
          ? incoming.quoteStyle
          : current.quoteStyle,
      commentStyle:
        weight > 0.5 && incoming.commentStyle
          ? incoming.commentStyle
          : current.commentStyle,
      namingConvention:
        weight > 0.5 && incoming.namingConvention
          ? incoming.namingConvention
          : current.namingConvention,
      errorHandling:
        weight > 0.5 && incoming.errorHandling
          ? incoming.errorHandling
          : current.errorHandling,
      preferTypes:
        incoming.preferTypes !== undefined
          ? incoming.preferTypes
          : current.preferTypes,
    };
  }

  /**
   * 合并报告风格
   */
  private mergeReportStyle(
    current: ReportStyleFingerprint,
    incoming: Partial<ReportStyleFingerprint>,
    weight: number
  ): ReportStyleFingerprint {
    return {
      chapterOrder:
        incoming.chapterOrder && incoming.chapterOrder.length > 0
          ? incoming.chapterOrder
          : current.chapterOrder,
      tablePreferred:
        incoming.tablePreferred !== undefined
          ? incoming.tablePreferred
          : current.tablePreferred,
      diagramTool:
        weight > 0.5 && incoming.diagramTool
          ? incoming.diagramTool
          : current.diagramTool,
      codeBlockLanguage:
        incoming.codeBlockLanguage || current.codeBlockLanguage,
      thinkingTone:
        weight > 0.5 && incoming.thinkingTone
          ? incoming.thinkingTone
          : current.thinkingTone,
      preferBulletPoints:
        incoming.preferBulletPoints !== undefined
          ? incoming.preferBulletPoints
          : current.preferBulletPoints,
      avgSectionLength: incoming.avgSectionLength
        ? Math.round(
            current.avgSectionLength * (1 - weight) +
              incoming.avgSectionLength * weight
          )
        : current.avgSectionLength,
    };
  }
}
