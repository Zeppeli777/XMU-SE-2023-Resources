// ============================================================================
// InMemoryBus — 内存消息总线实现 (MVP)
// ============================================================================
// 单机内存实现，支持通配符订阅、消息确认、Topic 隔离
// Phase 2 可无缝替换为 NatsBus
// ============================================================================

import { v4 as uuid } from "uuid";
import { Envelope, MessageHandler, Subscription } from "../types.js";
import { MessageBus } from "./bus.js";

interface SubscriberEntry {
  id: string;
  topicPattern: RegExp;
  handler: MessageHandler;
}

/**
 * 内存消息总线实现
 *
 * 特点：
 * - 零依赖，纯内存实现
 * - 支持通配符 "*" 匹配（转换为正则）
 * - 异步处理，不阻塞发布者
 * - 内置错误隔离：单个 Handler 报错不影响其他订阅者
 */
export class InMemoryBus implements MessageBus {
  private subscribers: Map<string, SubscriberEntry> = new Map();
  private shutdownFlag = false;

  async publish<T>(topic: string, envelope: Envelope<T>): Promise<string> {
    if (this.shutdownFlag) {
      throw new Error("MessageBus已关闭，无法发布消息");
    }

    const messageId = envelope.messageId || uuid();
    const fullEnvelope: Envelope<T> = {
      ...envelope,
      messageId,
      timestamp: envelope.timestamp || Date.now(),
    };

    // 异步通知所有匹配的订阅者（不阻塞发布者）
    const matchingSubscribers = Array.from(this.subscribers.values()).filter(
      (sub) => sub.topicPattern.test(topic)
    );

    // 并行执行所有匹配的 Handler，错误隔离
    await Promise.allSettled(
      matchingSubscribers.map(async (sub) => {
        try {
          await sub.handler(fullEnvelope as Envelope);
        } catch (error) {
          console.error(
            `[InMemoryBus] Handler error for topic "${topic}" (sub=${sub.id}):`,
            error
          );
          // 不向上传播错误，保证其他订阅者正常执行
        }
      })
    );

    return messageId;
  }

  async subscribe<T>(
    topic: string,
    handler: MessageHandler<T>
  ): Promise<Subscription> {
    if (this.shutdownFlag) {
      throw new Error("MessageBus已关闭，无法订阅");
    }

    const id = uuid();
    const topicPattern = this.patternToRegex(topic);

    const entry: SubscriberEntry = {
      id,
      topicPattern,
      handler: handler as MessageHandler,
    };

    this.subscribers.set(id, entry);

    return {
      id,
      topic,
      unsubscribe: async () => {
        this.subscribers.delete(id);
      },
    };
  }

  async unsubscribe(subscriptionId: string): Promise<void> {
    this.subscribers.delete(subscriptionId);
  }

  subscriberCount(topic: string): number {
    const regex = this.patternToRegex(topic);
    return Array.from(this.subscribers.values()).filter((sub) =>
      regex.test(topic)
    ).length;
  }

  activeTopics(): string[] {
    const topics = new Set<string>();
    // 从订阅模式中提取基础 Topic（去除通配符）
    for (const sub of this.subscribers.values()) {
      const base = sub.topicPattern.source
        .replace(/\\\.\\\*/g, "")
        .replace(/\^|\$/g, "");
      topics.add(base);
    }
    return Array.from(topics);
  }

  async shutdown(): Promise<void> {
    this.shutdownFlag = true;
    this.subscribers.clear();
  }

  /**
   * 将订阅 Topic 转换为正则表达式
   * 支持 "*" 作为单段通配符
   * 例如："task.*.completed" → /^task\.[^.]+\.completed$/
   */
  private patternToRegex(pattern: string): RegExp {
    const escaped = pattern
      .replace(/[.+?^${}()|[\]\\]/g, "\\$&") // 转义正则特殊字符
      .replace(/\\\*/g, "[^.]+"); // * → 匹配一段（非点号字符）
    return new RegExp(`^${escaped}$`);
  }
}
