package com.example.demo.dip.abstraction;

/**
 * 消息发送器抽象接口 —— 定义发送消息的契约。
 * <p>
 * 此为 DIP 中的"抽象层"：高层模块依赖此接口而非具体实现。
 * 低层模块（EmailSender、SmsSender）实现此接口。
 * </p>
 */
public interface MessageSender {

    /**
     * 发送消息。
     *
     * @param recipient 接收者
     * @param content   消息内容
     */
    void send(String recipient, String content);

    /**
     * 返回发送渠道名称，便于日志区分。
     *
     * @return 渠道名称（如 "Email"、"SMS"）
     */
    String getChannelName();
}
