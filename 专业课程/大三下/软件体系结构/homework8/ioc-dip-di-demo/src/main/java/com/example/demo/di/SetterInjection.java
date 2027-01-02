package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Component;

/**
 * Setter 注入示例 —— 适用于可选依赖。
 * <p>
 * 所属概念：DI —— Setter 注入。
 * 依赖通过 setter 方法注入，可在对象创建后动态替换或重新配置，
 * 适合有默认值或可选的依赖场景。
 * </p>
 */
@Component
public class SetterInjection {

    private static final Logger logger = LoggerFactory.getLogger(SetterInjection.class);

    private PaymentProcessor processor;

    /**
     * 通过 setter 方法注入 PaymentProcessor。
     * <p>
     * {@code @Autowired} 标注在 setter 上，Spring 会在创建 Bean 后调用此方法注入依赖。
     * 此处注入 PayPal 处理器（通过 @Qualifier 指定）。
     * </p>
     *
     * @param processor 要注入的支付处理器
     */
    @Autowired
    @Qualifier("payPalProcessor")
    public void setPaymentProcessor(PaymentProcessor processor) {
        this.processor = processor;
    }

    /**
     * 执行支付演示 —— 使用 setter 注入的处理器支付。
     *
     * @param amount 支付金额
     */
    public void processPayment(double amount) {
        logger.info("[Setter 注入] 依赖通过 setter 方法注入，可在运行时替换");
        if (processor != null) {
            logger.info("  结果: {}", processor.pay(amount));
        } else {
            logger.info("  结果: 未注入支付处理器（可选依赖为 null）");
        }
    }

    /**
     * 获取注入的支付方式名称，供测试验证。
     *
     * @return 支付方式描述
     */
    public String getInjectedMethod() {
        return processor != null ? processor.getPaymentMethod() : "无";
    }
}
