package com.example.demo.ioc;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 传统方式 —— 程序自己通过 {@code new} 创建并管理依赖对象。
 * <p>
 * 所属概念：IoC 反面示例。
 * 所有依赖的创建、组装、生命周期管理全部由调用方代码手动完成。
 * </p>
 */
public class TraditionalWay {

    private static final Logger logger = LoggerFactory.getLogger(TraditionalWay.class);

    private final MessageService service;

    /**
     * 传统构造：调用方自行决定使用哪个具体实现并 {@code new} 出来。
     * 调用方与具体实现强耦合。
     */
    public TraditionalWay() {
        this.service = new ConsoleMessageService(); // 直接 new 具体类 —— 强耦合
    }

    /**
     * 执行业务逻辑，委托给手动创建的服务对象。
     *
     * @param message 待发送的消息内容
     */
    public void sendMessage(String message) {
        logger.info("[传统方式] 开始处理消息...");
        service.send(message);
        logger.info("[传统方式] 消息处理完成");
    }

    /**
     * 内部具体实现 —— 控制台输出消息。
     * 调用方 TraditionalWay 直接依赖此类，违反 DIP。
     */
    static class ConsoleMessageService implements MessageService {
        @Override
        public void send(String message) {
            logger.info("  ConsoleMessageService 发送消息: {}", message);
        }
    }
}
