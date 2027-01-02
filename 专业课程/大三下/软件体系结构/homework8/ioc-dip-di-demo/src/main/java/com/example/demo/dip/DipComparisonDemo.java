package com.example.demo.dip;

import com.example.demo.dip.bad.TightCoupledNotification;
import com.example.demo.dip.good.DecoupledNotification;
import com.example.demo.dip.good.EmailSender;
import com.example.demo.dip.good.SmsSender;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * DIP 对比演示入口 —— 分别运行违反 DIP 与遵循 DIP 的两种通知服务。
 * <p>
 * 所属概念：DIP 对比演示。
 * 直观展示强耦合（违反 DIP）与面向抽象编程（遵循 DIP）的差异。
 * </p>
 */
@Component
public class DipComparisonDemo {

    private static final Logger logger = LoggerFactory.getLogger(DipComparisonDemo.class);

    /**
     * 运行 DIP 对比演示。
     */
    public void demonstrate() {
        logger.info("\n============ DIP 演示开始 ============");

        // 反面示例：违反 DIP —— 强耦合
        logger.info("\n--- 1. 违反 DIP（强耦合） ---");
        var bad = new TightCoupledNotification();
        bad.notify("student@xmu.edu.cn", "您的作业已提交");

        // 正面示例：遵循 DIP —— 面向抽象编程，可灵活切换实现
        logger.info("\n--- 2. 遵循 DIP（面向抽象，Email 实现） ---");
        var emailNotification = new DecoupledNotification(new EmailSender());
        emailNotification.notify("student@xmu.edu.cn", "您的作业已批改");

        logger.info("\n--- 3. 遵循 DIP（无缝切换为 SMS 实现） ---");
        var smsNotification = new DecoupledNotification(new SmsSender());
        smsNotification.notify("13800138000", "验证码: 9527");

        // 使用 Java 21 的 pattern matching + switch 特性
        logger.info("\n--- 4. Java 21 新特性演示：Pattern Matching ---");
        Object sender = new EmailSender();
        String channelInfo = switch (sender) {
            case EmailSender e -> e.getChannelName() + "（邮件渠道）";
            case SmsSender s -> s.getChannelName() + "（短信渠道）";
            default -> "未知渠道";
        };
        logger.info("  Pattern matching 结果: {}", channelInfo);

        logger.info("\n============ DIP 演示结束 ============");
    }
}
