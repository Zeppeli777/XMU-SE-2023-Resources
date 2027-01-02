package com.example.demo.dip.bad;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 违反 DIP 的反面示例 —— 高层通知服务直接 {@code new} 低层具体实现。
 * <p>
 * 所属概念：DIP 反面示例。
 * 此类直接依赖具体的 {@code BadEmailSender} 实现，
 * 若要切换为短信或其他渠道通知，必须修改此类源码 —— 违反"对修改关闭"原则。
 * </p>
 */
public class TightCoupledNotification {

    private static final Logger logger = LoggerFactory.getLogger(TightCoupledNotification.class);

    private final BadEmailSender emailSender; // 直接依赖具体类，而非抽象

    /**
     * 构造时直接 new 低层具体实现 —— 高层与低层强耦合。
     */
    public TightCoupledNotification() {
        this.emailSender = new BadEmailSender(); // 违反 DIP：依赖具体而非抽象
    }

    /**
     * 发送通知（仅支持邮件，无法灵活切换）。
     *
     * @param recipient 接收者
     * @param message   通知内容
     */
    public void notify(String recipient, String message) {
        logger.info("[违反DIP] 强耦合通知 —— 只能发送邮件");
        emailSender.sendEmail(recipient, message);
    }

    /**
     * 内部具体邮件发送类 —— 低层模块。
     * 若需新增 SMS 能力，必须修改 TightCoupledNotification 类本身。
     */
    static class BadEmailSender {
        void sendEmail(String recipient, String content) {
            LoggerFactory.getLogger(BadEmailSender.class)
                    .info("  BadEmailSender 发送邮件 -> {} : {}", recipient, content);
        }
    }
}
