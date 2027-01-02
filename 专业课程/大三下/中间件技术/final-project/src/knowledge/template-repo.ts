// ============================================================================
// Template Repository — 模板仓库
// ============================================================================
// 体现中间件概念：消息转换（Message Translator）、内容适配管道
// 存储和管理用户的历史报告/代码模板
// ============================================================================

import { v4 as uuid } from "uuid";
import { TemplateRecord } from "../core/types.js";

/**
 * 模板仓库
 *
 * 职责：
 * - 存储和管理模板（报告、代码、README）
 * - 按类型/课程/用户检索
 * - 按使用频率排序（热门模板优先推荐）
 * - 模板变量提取（如 {{courseName}}、{{date}}）
 */
export class TemplateRepository {
  private templates: Map<string, TemplateRecord> = new Map();

  /**
   * 添加模板
   */
  add(
    template: Omit<TemplateRecord, "id" | "createdAt" | "usageCount">
  ): TemplateRecord {
    const id = uuid();
    const record: TemplateRecord = {
      ...template,
      id,
      createdAt: Date.now(),
      usageCount: 0,
    };
    this.templates.set(id, record);
    return record;
  }

  /**
   * 按 ID 获取模板
   */
  get(id: string): TemplateRecord | undefined {
    const record = this.templates.get(id);
    if (record) {
      record.usageCount++;
    }
    return record;
  }

  /**
   * 按类型和课程检索模板
   */
  findByType(
    type: TemplateRecord["type"],
    courseId?: string,
    userId?: string
  ): TemplateRecord[] {
    let results = Array.from(this.templates.values()).filter(
      (t) => t.type === type
    );

    if (courseId) {
      results = results.filter((t) => t.courseId === courseId);
    }
    if (userId) {
      results = results.filter((t) => t.userId === userId);
    }

    // 按使用次数降序
    return results.sort((a, b) => b.usageCount - a.usageCount);
  }

  /**
   * 获取所有模板
   */
  getAll(): TemplateRecord[] {
    return Array.from(this.templates.values());
  }

  /**
   * 删除模板
   */
  delete(id: string): boolean {
    return this.templates.delete(id);
  }

  /**
   * 使用模板渲染内容
   * 将 {{variableName}} 替换为实际值
   */
  render(templateId: string, variables: Record<string, string>): string {
    const template = this.get(templateId);
    if (!template) {
      throw new Error(`模板不存在: "${templateId}"`);
    }

    let rendered = template.content;
    for (const [key, value] of Object.entries(variables)) {
      rendered = rendered.replace(
        new RegExp(`\\{\\{${key}\\}\\}`, "g"),
        value
      );
    }

    return rendered;
  }

  /**
   * 获取模板变量列表
   */
  getVariables(templateId: string): string[] {
    const template = this.templates.get(templateId);
    if (!template) return [];

    const matches = template.content.match(/\{\{(\w+)\}\}/g) || [];
    return [...new Set(matches.map((m) => m.slice(2, -2)))];
  }

  /**
   * 获取模板统计
   */
  stats(): {
    total: number;
    byType: Record<string, number>;
    mostUsed: TemplateRecord | null;
  } {
    const byType: Record<string, number> = {};
    for (const t of this.templates.values()) {
      byType[t.type] = (byType[t.type] || 0) + 1;
    }

    let mostUsed: TemplateRecord | null = null;
    for (const t of this.templates.values()) {
      if (!mostUsed || t.usageCount > mostUsed.usageCount) {
        mostUsed = t;
      }
    }

    return {
      total: this.templates.size,
      byType,
      mostUsed,
    };
  }

  /**
   * 清空模板库
   */
  clear(): void {
    this.templates.clear();
  }
}
