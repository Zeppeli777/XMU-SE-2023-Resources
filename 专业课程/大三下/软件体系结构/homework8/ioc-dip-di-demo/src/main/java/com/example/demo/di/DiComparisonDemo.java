package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * DI 对比演示入口 —— 依次展示构造器注入、Setter 注入、字段注入三种方式。
 * <p>
 * 所属概念：DI 对比演示。
 * 三种注入方式操作同一 {@link PaymentProcessor} 接口的不同实现，
 * 直观展示各自的语法和适用场景。
 * </p>
 */
@Component
public class DiComparisonDemo {

    private static final Logger logger = LoggerFactory.getLogger(DiComparisonDemo.class);

    private final ConstructorInjection constructorInjection;
    private final SetterInjection setterInjection;
    private final FieldInjection fieldInjection;

    /**
     * 构造器注入三个演示 Bean，各 Bean 内部已按各自方式完成依赖注入。
     *
     * @param constructorInjection 构造器注入示例
     * @param setterInjection      Setter 注入示例
     * @param fieldInjection       字段注入示例
     */
    public DiComparisonDemo(ConstructorInjection constructorInjection,
                            SetterInjection setterInjection,
                            FieldInjection fieldInjection) {
        this.constructorInjection = constructorInjection;
        this.setterInjection = setterInjection;
        this.fieldInjection = fieldInjection;
    }

    /**
     * 运行 DI 三种注入方式对比演示。
     */
    public void demonstrate() {
        logger.info("\n============ DI 演示开始 ============");

        logger.info("\n--- 1. 构造器注入（推荐方式） ---");
        logger.info("  优势: final 字段，不可变，必填依赖明确，线程安全");
        constructorInjection.processPayments(99.99);

        logger.info("\n--- 2. Setter 注入（可选依赖） ---");
        logger.info("  优势: 可在运行时替换，适合有默认值的可选依赖");
        setterInjection.processPayment(199.99);

        logger.info("\n--- 3. 字段注入（@Autowired 字段） ---");
        logger.info("  优势: 代码最简洁；劣势: 隐藏依赖，不利于单元测试");
        fieldInjection.processPayment(299.99);

        // Java 21 新特性：Record 类型演示
        logger.info("\n--- 4. Java 21 新特性：Record 支付结果 ---");
        var result = new PaymentResult(constructorInjection.getInjectedMethods(), 99.99);
        logger.info("  PaymentRecord: method={}, amount=¥{}",
                result.method(), String.format("%.2f", result.amount()));

        logger.info("\n============ DI 演示结束 ============");
    }

    /**
     * 支付结果 Record —— 不可变数据载体（Java 16+ 特性）。
     *
     * @param method 支付方式
     * @param amount 支付金额
     */
    public record PaymentResult(String method, double amount) {
    }
}
