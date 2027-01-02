package com.example.demo.dip.good;

import com.example.demo.dip.abstraction.MessageSender;
import com.example.demo.dip.abstraction.NotificationService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 遵循 DIP 的解耦通知服务 —— 依赖抽象 {@link MessageSender}，不依赖具体实现。
 * <p>
 * 所属概念：DIP 正面示例中的高层模块。
 * 通过构造器注入任意 {@link MessageSender} 实现，
 * 切换邮件/短信无需修改本类 —— 符合"对扩展开放，对修改关闭"。
 * </p>
 */
public class DecoupledNotification extends NotificationService {

    private static final Logger logger = LoggerFactory.getLogger(DecoupledNotification.class);

    /**
     * 构造器注入抽象依赖 —— 接收任意 {@link MessageSender} 实现。
     *
     * @param sender 消息发送器（抽象）
     */
    public DecoupledNotification(MessageSender sender) {
        super(sender);
    }

    @Override
    public void notify(String recipient, String message) {
        logger.info("[遵循DIP] 解耦通知 via {} —— 可灵活切换渠道", getChannelName());
        super.notify(recipient, message);
    }
}
