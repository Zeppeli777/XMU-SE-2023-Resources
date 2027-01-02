package com.example.demo;

import com.example.demo.dip.abstraction.MessageSender;
import com.example.demo.dip.bad.TightCoupledNotification;
import com.example.demo.dip.good.DecoupledNotification;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.*;

/**
 * DIP 单元测试 —— 验证违反 DIP 与遵循 DIP 两种设计的差异。
 */
@SpringBootTest
class DipTest {

    @Autowired
    @Qualifier("emailSender")
    private MessageSender emailSender;

    @Autowired
    @Qualifier("smsSender")
    private MessageSender smsSender;

    /**
     * 违反 DIP：TightCoupledNotification 直接依赖具体类，仍能运行但扩展性差。
     */
    @Test
    @DisplayName("违反 DIP：强耦合通知仍可运行")
    void testTightCoupledNotification() {
        var bad = new TightCoupledNotification();
        assertNotNull(bad);
        bad.notify("test@test.com", "测试");
    }

    /**
     * 遵循 DIP：通过抽象 MessageSender 注入 EmailSender 实现。
     */
    @Test
    @DisplayName("遵循 DIP：可注入 EmailSender 实现")
    void testDecoupledNotificationWithEmail() {
        var notification = new DecoupledNotification(emailSender);
        assertNotNull(notification);
        assertEquals("Email", notification.getChannelName());
        notification.notify("test@test.com", "测试邮件");
    }

    /**
     * 遵循 DIP：可无缝切换为 SmsSender 实现，无需修改高层代码。
     */
    @Test
    @DisplayName("遵循 DIP：可无缝切换为 SmsSender 实现")
    void testDecoupledNotificationWithSms() {
        var notification = new DecoupledNotification(smsSender);
        assertNotNull(notification);
        assertEquals("SMS", notification.getChannelName());
        notification.notify("13800138000", "测试短信");
    }

    /**
     * EmailSender 应为 MessageSender 接口的实现。
     */
    @Test
    @DisplayName("EmailSender 应实现 MessageSender 接口")
    void testEmailSenderIsMessageSender() {
        assertInstanceOf(MessageSender.class, emailSender);
    }

    /**
     * SmsSender 应为 MessageSender 接口的实现。
     */
    @Test
    @DisplayName("SmsSender 应实现 MessageSender 接口")
    void testSmsSenderIsMessageSender() {
        assertInstanceOf(MessageSender.class, smsSender);
    }
}
