package com.example.demo;

import com.example.demo.di.*;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationContext;

import static org.junit.jupiter.api.Assertions.*;

/**
 * DI 单元测试 —— 验证构造器注入、Setter 注入、字段注入三种方式的正确性。
 */
@SpringBootTest
class DiTest {

    @Autowired
    private ApplicationContext context;

    @Autowired
    private ConstructorInjection constructorInjection;

    @Autowired
    private SetterInjection setterInjection;

    @Autowired
    private FieldInjection fieldInjection;

    /**
     * 验证构造器注入：两种 PaymentProcessor 实现均被正确注入。
     */
    @Test
    @DisplayName("构造器注入：应注入信用卡和 PayPal 两种实现")
    void testConstructorInjection() {
        assertNotNull(constructorInjection);
        var methods = constructorInjection.getInjectedMethods();
        assertTrue(methods.contains("信用卡"), "应包含信用卡支付方式");
        assertTrue(methods.contains("PayPal"), "应包含 PayPal 支付方式");
        constructorInjection.processPayments(100.0);
    }

    /**
     * 验证 Setter 注入：PayPal 处理器被正确注入。
     */
    @Test
    @DisplayName("Setter 注入：应注入 PayPal 支付处理器")
    void testSetterInjection() {
        assertNotNull(setterInjection);
        assertEquals("PayPal", setterInjection.getInjectedMethod());
        setterInjection.processPayment(200.0);
    }

    /**
     * 验证字段注入：CreditCard 处理器被正确注入（@Primary）。
     */
    @Test
    @DisplayName("字段注入：应注入默认的信用卡支付处理器")
    void testFieldInjection() {
        assertNotNull(fieldInjection);
        assertEquals("信用卡", fieldInjection.getInjectedMethod());
        fieldInjection.processPayment(300.0);
    }

    /**
     * 验证 PaymentProcessor 为 sealed interface（Java 21 特性）。
     */
    @Test
    @DisplayName("Java 21 特性：PaymentProcessor 应为 sealed interface")
    void testSealedInterface() {
        assertTrue(PaymentProcessor.class.isSealed(), "PaymentProcessor 应为 sealed interface");
        var permittedSubclasses = PaymentProcessor.class.getPermittedSubclasses();
        assertNotNull(permittedSubclasses);
        assertEquals(2, permittedSubclasses.length, "应有两个允许的子类");
    }

    /**
     * 验证容器中存在两个 PaymentProcessor 实现。
     */
    @Test
    @DisplayName("容器中应有两个 PaymentProcessor Bean")
    void testMultiplePaymentProcessors() {
        var beans = context.getBeanNamesForType(PaymentProcessor.class);
        assertTrue(beans.length >= 2, "应至少有2个 PaymentProcessor Bean");
    }

    /**
     * 验证 PaymentResult Record 不可变性（Java 16+ 特性）。
     */
    @Test
    @DisplayName("Java 16+ 特性：PaymentResult Record 应正确工作")
    void testPaymentResultRecord() {
        var result = new DiComparisonDemo.PaymentResult("信用卡", 99.99);
        assertEquals("信用卡", result.method());
        assertEquals(99.99, result.amount(), 0.001);
        // Record 自动生成 equals/hashCode
        var same = new DiComparisonDemo.PaymentResult("信用卡", 99.99);
        assertEquals(result, same);
        assertEquals(result.hashCode(), same.hashCode());
    }
}
