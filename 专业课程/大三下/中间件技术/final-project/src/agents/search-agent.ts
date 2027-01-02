// ============================================================================
// Search Agent — 信息检索 Agent
// ============================================================================
// 能力：search
// 职责：从课程网站 / PDF / 文档中获取实验要求
// ============================================================================

import { BaseAgent, AgentConfig } from "./base-agent.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";

const SEARCH_AGENT_CONFIG: AgentConfig = {
  name: "SearchAgent",
  capabilities: ["search"],
  heartbeatInterval: 10_000,
  metadata: { description: "信息检索Agent：获取课程实验要求" },
};

/**
 * 信息检索 Agent
 *
 * MVP 阶段：模拟从课程网站获取实验要求
 * 增强阶段：接入真实的网页抓取 / API 调用
 */
export class SearchAgent extends BaseAgent {
  constructor(messageBus: MessageBus, registry: ServiceRegistry) {
    super(SEARCH_AGENT_CONFIG, messageBus, registry);
  }

  protected async execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { instanceId } = context;

    console.log(
      `[SearchAgent] 开始检索实验要求 (instance=${instanceId})`
    );

    // MVP：返回模拟的检索结果
    // 增强阶段：替换为真实的 HTTP 请求 / Puppeteer 抓取 / API 调用

    const mockRequirement = {
      title: "实验四：实现简单 KV 存储",
      course: "中间件技术",
      dueDate: "2026-06-15",
      description:
        "使用 TypeScript 实现一个基于内存的键值存储，支持基本的 CRUD 操作和过期机制",
      tasks: [
        "实现 SET/GET/DELETE 操作",
        "实现 TTL 过期机制",
        "实现数据持久化到磁盘",
        "编写单元测试",
        "撰写实验报告",
      ],
      deliverables: ["源代码 (GitHub 链接)", "实验报告 (PDF/Markdown)"],
    };

    // 模拟网络延迟
    await this.delay(500);

    console.log(`[SearchAgent] 检索完成: ${mockRequirement.title}`);

    return {
      requirement: mockRequirement,
      sourceUrl: "https://course.example.com/exp4",
      retrievedAt: new Date().toISOString(),
    };
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}
