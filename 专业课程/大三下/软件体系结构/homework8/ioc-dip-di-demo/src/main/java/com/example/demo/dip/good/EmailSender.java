package com.example.demo.dip.good;

import com.example.demo.dip.abstraction.MessageSender;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 邮件发送器 —— {@link MessageSender} 接口的实现。
 * <p>
 * 所属概念：DIP 正面示例中的低层模块。
 * 实现抽象接口，具体细节封装在类内部，对高层模块透明。
 * </p>
 */
public class EmailSender implements MessageSender {

    private static final Logger logger = LoggerFactory.getLogger(EmailSender.class);

    @Override
    public void send(String recipient, String content) {
        logger.info("  [Email] 发送邮件至 {}，内容: {}", recipient, content);
    }

    @Override
    public String getChannelName() {
        return "Email";
    }
}
