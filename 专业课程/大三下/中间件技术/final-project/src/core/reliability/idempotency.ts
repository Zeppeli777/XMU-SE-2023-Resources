// ============================================================================
// Idempotency Store — 幂等性控制
// ============================================================================
// 体现中间件概念：幂等性保证（At-Least-Once → Exactly-Once）
// 防止重复提交作业、重复执行相同任务
// ============================================================================

import { v4 as uuid } from "uuid";

/** 幂等记录 */
interface IdempotencyRecord {
  key: string;
  result: unknown;
  timestamp: number;
  ttl: number; // 过期时间 (ms)
}

/**
 * 幂等性存储
 *
 * 使用场景：
 * - Agent 收到重复消息时，返回缓存结果而非重复执行
 * - 提交 Agent 防止重复提交作业
 * - 幂等 Key 由业务方生成（如 "submit:course123:exp4"）
 */
export class IdempotencyStore {
  private records: Map<string, IdempotencyRecord> = new Map();
  private cleanupTimer?: NodeJS.Timeout;

  /**
   * 检查是否已处理过该幂等 Key
   * @returns 之前的执行结果，未处理过则返回 null
   */
  check(key: string): unknown | null {
    const record = this.records.get(key);
    if (!record) return null;

    // 检查是否过期
    if (Date.now() - record.timestamp > record.ttl) {
      this.records.delete(key);
      return null;
    }

    return record.result;
  }

  /**
   * 标记幂等 Key 已处理
   */
  mark(key: string, result: unknown, ttl: number = 3600_000): void {
    this.records.set(key, {
      key,
      result,
      timestamp: Date.now(),
      ttl,
    });
  }

  /**
   * 尝试执行（仅首次执行，后续返回缓存结果）
   *
   * @param key 幂等 Key
   * @param fn 执行函数
   * @param ttl 缓存 TTL (ms)，默认 1 小时
   */
  async executeOnce<T>(
    key: string,
    fn: () => Promise<T>,
    ttl: number = 3600_000
  ): Promise<T> {
    const cached = this.check(key);
    if (cached !== null) {
      return cached as T;
    }

    const result = await fn();
    this.mark(key, result, ttl);
    return result;
  }

  /**
   * 启动过期清理定时器
   */
  startCleanup(intervalMs: number = 60_000): void {
    this.cleanupTimer = setInterval(() => {
      const now = Date.now();
      for (const [key, record] of this.records) {
        if (now - record.timestamp > record.ttl) {
          this.records.delete(key);
        }
      }
    }, intervalMs);
  }

  /**
   * 停止清理定时器
   */
  stopCleanup(): void {
    if (this.cleanupTimer) {
      clearInterval(this.cleanupTimer);
      this.cleanupTimer = undefined;
    }
  }

  /**
   * 获取记录数量（观测用）
   */
  get size(): number {
    return this.records.size;
  }

  /**
   * 清空所有记录
   */
  clear(): void {
    this.records.clear();
  }
}
