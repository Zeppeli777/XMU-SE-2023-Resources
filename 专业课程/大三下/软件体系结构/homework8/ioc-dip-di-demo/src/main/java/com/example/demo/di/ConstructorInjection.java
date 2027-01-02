package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;

/**
 * 构造器注入示例 —— 推荐方式，适用于必填依赖。
 * <p>
 * 所属概念：DI —— 构造器注入。
 * 依赖通过 {@code final} 字段 + 构造器参数传入，
 * 对象创建后依赖不可变，保证线程安全和不可变性。
 * </p>
 */
@Component
public class ConstructorInjection {

    private static final Logger logger = LoggerFactory.getLogger(ConstructorInjection.class);

    private final PaymentProcessor creditCard;
    private final PaymentProcessor payPal;

    /**
     * 通过构造器同时注入同一接口的两个不同实现。
     * <p>
     * {@code @Qualifier} 指定具体 Bean 名称，避免按类型匹配时的歧义。
     * </p>
     *
     * @param creditCard 信用卡支付处理器（@Primary 默认）
     * @param payPal     PayPal 支付处理器（按名称限定）
     */
    public ConstructorInjection(
            PaymentProcessor creditCard,
            @Qualifier("payPalProcessor") PaymentProcessor payPal) {
        this.creditCard = creditCard;
        this.payPal = payPal;
    }

    /**
     * 执行支付演示 —— 使用构造器注入的两个处理器分别支付。
     *
     * @param amount 支付金额
     */
    public void processPayments(double amount) {
        logger.info("[构造器注入] 依赖为 final 字段，对象创建后不可变");
        logger.info("  结果1: {}", creditCard.pay(amount));
        logger.info("  结果2: {}", payPal.pay(amount));
    }

    /**
     * 获取注入的支付方式列表，供测试验证。
     *
     * @return 支付方式描述
     */
    public String getInjectedMethods() {
        return creditCard.getPaymentMethod() + " + " + payPal.getPaymentMethod();
    }
}
