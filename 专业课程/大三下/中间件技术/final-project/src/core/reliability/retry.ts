// ============================================================================
// Retry Engine — 指数退避重试
// ============================================================================
// 体现中间件概念：可靠性保证（Retry with Exponential Backoff）
// ============================================================================

/** 重试策略配置 */
export interface RetryConfig {
  /** 最大重试次数 */
  maxRetries: number;
  /** 初始延迟 (ms) */
  initialDelay: number;
  /** 退避倍数 */
  backoffMultiplier: number;
  /** 最大延迟 (ms) */
  maxDelay: number;
  /** 是否添加随机抖动（避免惊群效应） */
  jitter: boolean;
}

/** 默认重试配置 */
export const DEFAULT_RETRY_CONFIG: RetryConfig = {
  maxRetries: 3,
  initialDelay: 1000,
  backoffMultiplier: 2,
  maxDelay: 30_000,
  jitter: true,
};

/**
 * 计算第 N 次重试的延迟时间
 * 公式：min(initialDelay * multiplier^attempt, maxDelay) + jitter
 */
export function calculateDelay(
  attempt: number,
  config: RetryConfig = DEFAULT_RETRY_CONFIG
): number {
  if (attempt < 0) return 0;

  const exponentialDelay =
    config.initialDelay * Math.pow(config.backoffMultiplier, attempt);
  const cappedDelay = Math.min(exponentialDelay, config.maxDelay);

  if (config.jitter) {
    // 添加 ±25% 随机抖动
    const jitter = cappedDelay * 0.25 * (Math.random() * 2 - 1);
    return Math.round(cappedDelay + jitter);
  }

  return cappedDelay;
}

/**
 * 带重试的函数执行器
 *
 * @param fn 异步执行函数
 * @param config 重试配置
 * @param onRetry 重试回调（用于日志/观测）
 */
export async function withRetry<T>(
  fn: (attempt: number) => Promise<T>,
  config: RetryConfig = DEFAULT_RETRY_CONFIG,
  onRetry?: (attempt: number, error: Error, delay: number) => void
): Promise<T> {
  let lastError: Error | undefined;

  for (let attempt = 0; attempt <= config.maxRetries; attempt++) {
    try {
      return await fn(attempt);
    } catch (error) {
      lastError = error instanceof Error ? error : new Error(String(error));

      if (attempt >= config.maxRetries) {
        throw new Error(
          `重试 ${config.maxRetries} 次后仍失败: ${lastError.message}`,
          { cause: lastError }
        );
      }

      const delay = calculateDelay(attempt, config);
      onRetry?.(attempt, lastError, delay);
      await sleep(delay);
    }
  }

  throw lastError;
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
