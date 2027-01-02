package com.example.demo.di;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * PayPal 支付处理器 —— {@link PaymentProcessor} 的另一种实现。
 * <p>
 * 与 {@link CreditCardProcessor} 实现同一 {@code sealed interface}，
 * 通过 DI 可无缝替换，展示接口多态与依赖注入的结合。
 * </p>
 */
public final class PayPalProcessor implements PaymentProcessor {

    private static final Logger logger = LoggerFactory.getLogger(PayPalProcessor.class);

    @Override
    public String pay(double amount) {
        logger.info("  [PayPal] 处理支付 ¥{}", String.format("%.2f", amount));
        return "PayPal支付成功，金额: ¥" + String.format("%.2f", amount);
    }

    @Override
    public String getPaymentMethod() {
        return "PayPal";
    }
}
