/**
 * DIP 抽象层 —— 定义高层模块和低层模块共同依赖的接口契约。
 * <p>
 * 遵循 DIP：高层 NotificationService 依赖 {@link MessageSender} 抽象，
 * 低层 EmailSender / SmsSender 实现该抽象，二者解耦。
 * </p>
 */
package com.example.demo.dip.abstraction;
