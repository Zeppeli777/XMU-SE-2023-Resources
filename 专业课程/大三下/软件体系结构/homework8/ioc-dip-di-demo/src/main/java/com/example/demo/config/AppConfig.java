package com.example.demo.config;

import com.example.demo.di.CreditCardProcessor;
import com.example.demo.di.PaymentProcessor;
import com.example.demo.di.PayPalProcessor;
import com.example.demo.dip.abstraction.MessageSender;
import com.example.demo.dip.good.EmailSender;
import com.example.demo.dip.good.SmsSender;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Primary;

/**
 * Spring Java Config 配置类，集中定义所有演示用 Bean。
 * <p>
 * 使用 {@code @Configuration} + {@code @Bean} 替代 XML 配置，
 * 展示纯 Java 方式声明 Bean 的 Spring IoC 用法。
 * </p>
 */
@Configuration
public class AppConfig {

    /**
     * 注册 EmailSender 作为默认 MessageSender 实现。
     *
     * @return EmailSender 实例
     */
    @Bean
    @Primary
    public MessageSender emailSender() {
        return new EmailSender();
    }

    /**
     * 注册 SmsSender 作为另一 MessageSender 实现，通过限定符区分。
     *
     * @return SmsSender 实例
     */
    @Bean
    public MessageSender smsSender() {
        return new SmsSender();
    }

    /**
     * 注册 CreditCardProcessor 作为默认 PaymentProcessor 实现。
     *
     * @return CreditCardProcessor 实例
     */
    @Bean
    @Primary
    public PaymentProcessor creditCardProcessor() {
        return new CreditCardProcessor();
    }

    /**
     * 注册 PayPalProcessor 作为另一 PaymentProcessor 实现。
     *
     * @return PayPalProcessor 实例
     */
    @Bean
    public PaymentProcessor payPalProcessor() {
        return new PayPalProcessor();
    }
}
