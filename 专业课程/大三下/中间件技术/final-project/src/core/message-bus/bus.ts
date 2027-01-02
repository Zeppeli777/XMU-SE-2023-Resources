// ============================================================================
// Message Bus — 消息总线抽象接口
// ============================================================================
// 体现中间件概念：消息队列 / Pub/Sub
// Agent 之间通过 Topic 异步解耦通信
// ============================================================================

import { Envelope, MessageHandler, Subscription } from "../types.js";

/**
 * 消息总线抽象接口
 *
 * 设计原则：
 * - Topic-based Pub/Sub：Agent 按主题发布/订阅，解耦通信双方
 * - 支持通配符订阅：订阅 "task.*.completed" 可匹配所有完成任务
 * - 消息确认：保证至少一次交付
 * - 可插拔实现：InMemoryBus (MVP) → NatsBus (增强)
 */
export interface MessageBus {
  /**
   * 发布消息到指定 Topic
   * @returns 消息 ID
   */
  publish<T>(topic: string, envelope: Envelope<T>): Promise<string>;

  /**
   * 订阅指定 Topic
   * @param topic 支持通配符 "*"
   * @param handler 消息处理函数
   * @returns 订阅句柄
   */
  subscribe<T>(
    topic: string,
    handler: MessageHandler<T>
  ): Promise<Subscription>;

  /**
   * 取消订阅
   */
  unsubscribe(subscriptionId: string): Promise<void>;

  /**
   * 获取当前订阅者数量（观测用）
   */
  subscriberCount(topic: string): number;

  /**
   * 获取所有活跃 Topic（观测用）
   */
  activeTopics(): string[];

  /**
   * 关闭消息总线，释放资源
   */
  shutdown(): Promise<void>;
}
