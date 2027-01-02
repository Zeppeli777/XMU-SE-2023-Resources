package com.example.demo.ioc;

/**
 * 消息服务抽象接口 —— 定义发送消息的契约。
 * <p>
 * 传统方式和 IoC 方式共享此接口，以保持对比的公平性。
 * </p>
 */
public interface MessageService {

    /**
     * 发送消息。
     *
     * @param message 消息内容
     */
    void send(String message);
}
