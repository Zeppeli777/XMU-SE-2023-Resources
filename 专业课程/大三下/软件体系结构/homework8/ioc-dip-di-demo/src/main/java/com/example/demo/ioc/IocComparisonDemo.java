package com.example.demo.ioc;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * IoC 对比演示入口 —— 分别运行传统方式和 IoC 方式，展示输出一致性。
 * <p>
 * 所属概念：IoC 对比演示。
 * 通过运行传统 new 方式与 Spring 容器管理方式，直观展示 IoC 带来的松耦合优势。
 * </p>
 */
@Component
public class IocComparisonDemo {

    private static final Logger logger = LoggerFactory.getLogger(IocComparisonDemo.class);

    private final IocWay iocWay;

    /**
     * 通过 Spring 注入 IocWay 实例（内部已由容器装配好依赖）。
     *
     * @param iocWay IoC 方式的业务 Bean
     */
    public IocComparisonDemo(IocWay iocWay) {
        this.iocWay = iocWay;
    }

    /**
     * 运行 IoC 对比演示。
     * <p>
     * 先展示传统 new 方式，再展示 Spring 容器方式，
     * 两次运行输出一致，但依赖管理方式截然不同。
     * </p>
     */
    public void demonstrate() {
        logger.info("\n============ IoC 演示开始 ============");

        // 传统方式：调用方自己 new 依赖
        logger.info("\n--- 1. 传统方式（手动 new） ---");
        var traditional = new TraditionalWay();
        traditional.sendMessage("Hello from Traditional Way!");

        // IoC 方式：Spring 容器管理依赖
        logger.info("\n--- 2. IoC 方式（容器管理） ---");
        iocWay.sendMessage("Hello from IoC Way!");

        logger.info("\n============ IoC 演示结束 ============");
    }
}
