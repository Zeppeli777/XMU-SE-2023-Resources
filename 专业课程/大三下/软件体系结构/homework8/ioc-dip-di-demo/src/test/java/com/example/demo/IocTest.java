package com.example.demo;

import com.example.demo.ioc.ConsoleMessageService;
import com.example.demo.ioc.IocWay;
import com.example.demo.ioc.TraditionalWay;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationContext;

import static org.junit.jupiter.api.Assertions.*;

/**
 * IoC 单元测试 —— 验证传统方式与 Spring 容器方式的正确性。
 */
@SpringBootTest
class IocTest {

    @Autowired
    private ApplicationContext context;

    @Autowired
    private IocWay iocWay;

    /**
     * 验证传统方式能正常创建对象并执行。
     */
    @Test
    @DisplayName("传统方式：手动 new 创建对象应成功")
    void testTraditionalWay() {
        var traditional = new TraditionalWay();
        assertNotNull(traditional, "传统方式对象不应为 null");
        traditional.sendMessage("测试消息"); // 无异常即通过
    }

    /**
     * 验证 IoC 方式：Spring 容器正确注入了 MessageService 实现。
     */
    @Test
    @DisplayName("IoC 方式：Spring 容器应正确注入依赖")
    void testIocWayInjection() {
        assertNotNull(iocWay, "IocWay Bean 应由容器注入");
        iocWay.sendMessage("测试消息"); // 无异常即通过
    }

    /**
     * 验证 ConsoleMessageService 被 Spring 正确托管。
     */
    @Test
    @DisplayName("IoC 方式：ConsoleMessageService 应为 Spring 托管的 Bean")
    void testConsoleMessageServiceIsBean() {
        var bean = context.getBean(ConsoleMessageService.class);
        assertNotNull(bean, "ConsoleMessageService 应为容器中的 Bean");
    }

    /**
     * 验证 IoC 容器中存在 MessageService 实现。
     */
    @Test
    @DisplayName("IoC 方式：容器中应有 MessageService 实现")
    void testMessageServiceInContext() {
        var bean = context.getBean("consoleMessageService");
        assertNotNull(bean, "名为 consoleMessageService 的 Bean 应存在");
    }
}
