package com.example.demo.di;

/**
 * 支付处理器抽象接口 —— 定义支付操作的契约。
 * <p>
 * 三种注入方式共享此接口，分别注入不同实现（CreditCard / PayPal），
 * 展示同一接口的不同实现如何通过 DI 灵活替换。
 * </p>
 */
public sealed interface PaymentProcessor permits CreditCardProcessor, PayPalProcessor {

    /**
     * 执行支付。
     *
     * @param amount 支付金额
     * @return 支付结果描述
     */
    String pay(double amount);

    /**
     * 返回支付方式名称。
     *
     * @return 支付方式（如"信用卡"、"PayPal"）
     */
    String getPaymentMethod();
}
