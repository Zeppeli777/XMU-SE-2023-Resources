package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 信用卡支付处理器 —— {@link PaymentProcessor} 的实现。
 * <p>
 * 使用 {@code record} 类型（Java 16+ 新特性）实现不可变数据载体，
 * 结合 {@code final class} 满足 {@code sealed interface} 约束。
 * </p>
 */
public final class CreditCardProcessor implements PaymentProcessor {

    private static final Logger logger = LoggerFactory.getLogger(CreditCardProcessor.class);

    @Override
    public String pay(double amount) {
        logger.info("  [CreditCard] 处理支付 ¥{}", String.format("%.2f", amount));
        return "信用卡支付成功，金额: ¥" + String.format("%.2f", amount);
    }

    @Override
    public String getPaymentMethod() {
        return "信用卡";
    }
}
