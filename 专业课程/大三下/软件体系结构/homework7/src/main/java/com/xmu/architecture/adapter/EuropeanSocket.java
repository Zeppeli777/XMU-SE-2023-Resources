package com.xmu.architecture.adapter;

/**
 * 欧洲电源插座接口（圆头插孔）。
 *
 * <p>代表使用圆形插针的电气设备接口标准（如欧洲大陆使用的 Type C/E/F 插座）。
 * 任何符合欧洲标准的设备都必须实现此接口。</p>
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public interface EuropeanSocket {

    /**
     * 使用圆形插针连接电源。
     *
     * @return 连接结果描述
     */
    String connectWithRoundPins();

    /**
     * 获取该插座的标准电压。
     *
     * @return 电压值（如 "220V"）
     */
    String getVoltage();

    /**
     * 获取插座类型标识。
     *
     * @return 插座类型名称
     */
    String getSocketType();
}
