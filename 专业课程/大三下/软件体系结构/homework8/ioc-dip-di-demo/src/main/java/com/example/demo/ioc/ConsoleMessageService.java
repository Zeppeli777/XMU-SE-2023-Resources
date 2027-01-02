package com.example.demo.ioc;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Spring 托管的 MessageService 实现 —— 将消息输出到控制台。
 * <p>
 * 使用 {@code @Component} 注解，由 Spring 自动扫描并注册为 Bean。
 * 当 {@link IocWay} 需要 {@link MessageService} 时，Spring 自动注入此实例。
 * </p>
 */
@Component
public class ConsoleMessageService implements MessageService {

    private static final Logger logger = LoggerFactory.getLogger(ConsoleMessageService.class);

    @Override
    public void send(String message) {
        logger.info("  [Spring托管] ConsoleMessageService 发送消息: {}", message);
    }
}
