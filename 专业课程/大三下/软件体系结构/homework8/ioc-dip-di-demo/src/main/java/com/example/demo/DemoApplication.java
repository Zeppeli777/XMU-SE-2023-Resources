package com.example.demo;

import com.example.demo.di.DiComparisonDemo;
import com.example.demo.dip.DipComparisonDemo;
import com.example.demo.ioc.IocComparisonDemo;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Spring Boot 启动类，负责自动运行所有 IoC / DIP / DI 演示模块。
 * <p>
 * 启动后依次执行三个对比演示，在控制台输出清晰的日志分隔线。
 * </p>
 */
@SpringBootApplication
public class DemoApplication implements CommandLineRunner {

    private static final Logger logger = LoggerFactory.getLogger(DemoApplication.class);

    private final IocComparisonDemo iocDemo;
    private final DipComparisonDemo dipDemo;
    private final DiComparisonDemo diDemo;

    /**
     * 构造器注入三个演示模块的入口 Bean。
     *
     * @param iocDemo IoC 对比演示
     * @param dipDemo DIP 对比演示
     * @param diDemo  DI 对比演示
     */
    public DemoApplication(IocComparisonDemo iocDemo,
                           DipComparisonDemo dipDemo,
                           DiComparisonDemo diDemo) {
        this.iocDemo = iocDemo;
        this.dipDemo = dipDemo;
        this.diDemo = diDemo;
    }

    /**
     * 应用程序入口。
     *
     * @param args 命令行参数
     */
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }

    @Override
    public void run(String... args) {
        logger.info("\n\n============================================================");
        logger.info("  Homework 8 —— IoC / DIP / DI 演示项目启动");
        logger.info("  厦门大学 | 2026年5月5日");
        logger.info("============================================================\n");

        iocDemo.demonstrate();
        dipDemo.demonstrate();
        diDemo.demonstrate();

        logger.info("\n============================================================");
        logger.info("  所有演示完成！");
        logger.info("============================================================\n");
    }
}
