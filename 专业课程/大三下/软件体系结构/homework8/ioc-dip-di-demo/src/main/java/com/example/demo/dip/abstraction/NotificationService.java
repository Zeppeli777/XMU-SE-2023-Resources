package com.example.demo.dip.abstraction;

/**
 * 通知服务 —— 高层模块，依赖 {@link MessageSender} 抽象接口而非具体实现。
 * <p>
 * 此类演示 DIP 的核心：高层策略（发送通知）不依赖低层细节（邮件/SMS 具体实现），
 * 二者都依赖 MessageSender 抽象。
 * </p>
 */
public abstract class NotificationService {

    private final MessageSender sender;

    /**
     * 构造器注入抽象依赖 —— 接收任意 MessageSender 实现。
     *
     * @param sender 消息发送器（抽象，不指定具体实现）
     */
    protected NotificationService(MessageSender sender) {
        this.sender = sender;
    }

    /**
     * 发送通知。
     *
     * @param recipient 接收者
     * @param message   通知内容
     */
    public void notify(String recipient, String message) {
        sender.send(recipient, message);
    }

    /**
     * 获取当前使用的发送渠道名称。
     *
     * @return 渠道名称
     */
    public String getChannelName() {
        return sender.getChannelName();
    }
}
