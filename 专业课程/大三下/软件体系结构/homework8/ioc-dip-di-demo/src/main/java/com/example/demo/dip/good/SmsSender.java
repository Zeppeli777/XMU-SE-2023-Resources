package com.example.demo.dip.good;

import com.example.demo.dip.abstraction.MessageSender;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 短信发送器 —— {@link MessageSender} 接口的另一种实现。
 * <p>
 * 所属概念：DIP 正面示例中的低层模块。
 * 无需修改高层 NotificationService 即可替换 EmailSender，
 * 展示 DIP 带来的可扩展性。
 * </p>
 */
public class SmsSender implements MessageSender {

    private static final Logger logger = LoggerFactory.getLogger(SmsSender.class);

    @Override
    public void send(String recipient, String content) {
        logger.info("  [SMS] 发送短信至 {}，内容: {}", recipient, content);
    }

    @Override
    public String getChannelName() {
        return "SMS";
    }
}
