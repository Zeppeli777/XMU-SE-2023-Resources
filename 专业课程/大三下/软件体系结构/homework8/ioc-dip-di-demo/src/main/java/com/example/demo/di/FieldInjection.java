package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

/**
 * 字段注入示例 —— 最简洁但不可变性和可测试性最弱。
 * <p>
 * 所属概念：DI —— 字段注入。
 * 通过 {@code @Autowired} 直接标注在字段上，无需构造器或 setter。
 * 简洁但隐藏了依赖关系，不利于单元测试（需反射或 Spring 容器支持）。
 * </p>
 */
@Component
public class FieldInjection {

    private static final Logger logger = LoggerFactory.getLogger(FieldInjection.class);

    @Autowired
    private PaymentProcessor creditCardProcessor; // 按类型注入，@Primary 默认

    /**
     * 执行支付演示 —— 使用字段注入的处理器支付。
     * <p>
     * 注意：字段注入的依赖在构造完成后才由容器设置，
     * 因此构造器中不能使用此字段。
     * </p>
     *
     * @param amount 支付金额
     */
    public void processPayment(double amount) {
        logger.info("[字段注入] 依赖通过 @Autowired 直接注入字段，代码最简洁");
        logger.info("  结果: {}", creditCardProcessor.pay(amount));
    }

    /**
     * 获取注入的支付方式名称，供测试验证。
     *
     * @return 支付方式描述
     */
    public String getInjectedMethod() {
        return creditCardProcessor.getPaymentMethod();
    }
}
