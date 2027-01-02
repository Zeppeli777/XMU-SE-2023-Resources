package com.example.demo.ioc;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * IoC 方式 —— Spring 容器管理 Bean 的生命周期与依赖注入。
 * <p>
 * 所属概念：IoC 正面示例。
 * 对象的创建、组装由 Spring IoC 容器负责，调用方无需 {@code new}。
 * </p>
 */
@Component
public class IocWay {

    private static final Logger logger = LoggerFactory.getLogger(IocWay.class);

    private final MessageService service;

    /**
     * 构造器注入：Spring 容器自动将 {@link MessageService} 的实现注入进来。
     * 调用方不需要知道具体是哪个实现类 —— 由容器决定。
     *
     * @param service 由 Spring 容器注入的消息服务实现
     */
    public IocWay(MessageService service) {
        this.service = service; // 容器注入，不 new —— 松耦合
    }

    /**
     * 执行业务逻辑，委托给容器注入的服务对象。
     *
     * @param message 待发送的消息内容
     */
    public void sendMessage(String message) {
        logger.info("[IoC 方式] 开始处理消息...");
        service.send(message);
        logger.info("[IoC 方式] 消息处理完成");
    }
}
