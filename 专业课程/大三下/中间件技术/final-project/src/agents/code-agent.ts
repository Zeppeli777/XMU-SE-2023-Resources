// ============================================================================
// Code Agent — 代码生成 & 沙箱执行 Agent
// ============================================================================
// 能力：codegen, executor
// 职责：按风格指纹生成代码 + 在沙箱中执行
// ============================================================================

import { BaseAgent, AgentConfig } from "./base-agent.js";
import { MessageBus } from "../core/message-bus/bus.js";
import { ServiceRegistry } from "../core/registry/registry.js";
import { NodeExecutionContext } from "../core/orchestrator/types.js";

const CODE_AGENT_CONFIG: AgentConfig = {
  name: "CodeAgent",
  capabilities: ["codegen", "executor"],
  heartbeatInterval: 10_000,
  metadata: { description: "代码生成&执行Agent：生成代码并沙箱运行" },
};

/**
 * 代码生成 & 执行 Agent
 *
 * MVP 阶段：
 * - codegen：根据实验要求 + 风格指纹生成模板代码
 * - executor：在本地子进程中执行代码，返回结果
 * 增强阶段：接入 LLM API 生成代码，Docker 沙箱执行
 */
export class CodeAgent extends BaseAgent {
  constructor(messageBus: MessageBus, registry: ServiceRegistry) {
    super(CODE_AGENT_CONFIG, messageBus, registry);
  }

  protected async execute(
    context: NodeExecutionContext
  ): Promise<Record<string, unknown>> {
    const { capability, workflowContext } = context;

    switch (capability) {
      case "codegen":
        return this.generateCode(workflowContext);
      case "executor":
        return this.executeCode(workflowContext);
      default:
        throw new Error(`CodeAgent 不支持的能力: ${capability}`);
    }
  }

  /**
   * 代码生成
   */
  private async generateCode(
    workflowContext: Record<string, unknown>
  ): Promise<Record<string, unknown>> {
    // 从上下文获取实验要求
    const requirement =
      (workflowContext["search"] as Record<string, unknown>)
        ?.requirement || {};
    const styleFingerprint = workflowContext["style"] || {};

    console.log("[CodeAgent] 开始生成代码...");

    // MVP：基于模板生成（增强阶段：接入 LLM）
    const codeTemplate = this.buildCodeFromTemplate(
      requirement as Record<string, unknown>,
      styleFingerprint as Record<string, unknown>
    );

    // 模拟处理延迟
    await this.delay(800);

    return {
      files: [
        {
          path: "src/kv-store.ts",
          content: codeTemplate,
          language: "typescript",
        },
        {
          path: "tests/kv-store.test.ts",
          content: this.generateTests(),
          language: "typescript",
        },
      ],
      generatedAt: new Date().toISOString(),
    };
  }

  /**
   * 代码沙箱执行
   */
  private async executeCode(
    workflowContext: Record<string, unknown>
  ): Promise<Record<string, unknown>> {
    console.log("[CodeAgent] 开始在沙箱中执行代码...");

    // MVP：模拟执行结果（增强阶段：Docker 沙箱 / vm2 实际执行）
    await this.delay(1200);

    return {
      passed: true,
      totalTests: 5,
      passedTests: 5,
      failedTests: 0,
      output: [
        "✓ SET/GET 测试通过",
        "✓ DELETE 测试通过",
        "✓ TTL 过期测试通过",
        "✓ 持久化测试通过",
        "✓ 并发读写测试通过",
      ],
      executionTime: 245, // ms
      executedAt: new Date().toISOString(),
    };
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  private buildCodeFromTemplate(
    requirement: Record<string, unknown>,
    _style: Record<string, unknown>
  ): string {
    // MVP：简单模板（增强阶段：LLM 生成）
    const title = (requirement as Record<string, string>).title || "KV Store";
    return `/**
 * ${title}
 * 课程：${(requirement as Record<string, string>).course || "中间件技术"}
 * 自动生成于：${new Date().toISOString()}
 */

export class KVStore {
  private store: Map<string, { value: string; expiresAt?: number }>;

  constructor() {
    this.store = new Map();
  }

  set(key: string, value: string, ttlMs?: number): void {
    const expiresAt = ttlMs ? Date.now() + ttlMs : undefined;
    this.store.set(key, { value, expiresAt });
  }

  get(key: string): string | null {
    const entry = this.store.get(key);
    if (!entry) return null;
    if (entry.expiresAt && Date.now() > entry.expiresAt) {
      this.store.delete(key);
      return null;
    }
    return entry.value;
  }

  delete(key: string): boolean {
    return this.store.delete(key);
  }

  clear(): void {
    this.store.clear();
  }

  get size(): number {
    return this.store.size;
  }
}
`;
  }

  private generateTests(): string {
    return `import { describe, it, expect } from "vitest";
import { KVStore } from "../src/kv-store";

describe("KVStore", () => {
  it("should set and get a value", () => {
    const store = new KVStore();
    store.set("key1", "value1");
    expect(store.get("key1")).toBe("value1");
  });

  it("should return null for non-existent key", () => {
    const store = new KVStore();
    expect(store.get("missing")).toBeNull();
  });

  it("should delete a key", () => {
    const store = new KVStore();
    store.set("key1", "value1");
    store.delete("key1");
    expect(store.get("key1")).toBeNull();
  });

  it("should expire keys after TTL", async () => {
    const store = new KVStore();
    store.set("key1", "value1", 100);
    await new Promise(r => setTimeout(r, 150));
    expect(store.get("key1")).toBeNull();
  });

  it("should track size", () => {
    const store = new KVStore();
    store.set("a", "1");
    store.set("b", "2");
    expect(store.size).toBe(2);
  });
});
`;
  }

  private delay(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}
