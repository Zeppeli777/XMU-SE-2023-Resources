package com.xmu.architecture.adapter;

/**
 * 美国电源插座接口（扁头插孔）。
 *
 * <p>代表使用扁平插针的电气设备接口标准（如美国/加拿大使用的 Type A/B 插座）。
 * 任何符合美标电气标准的设备都必须实现此接口。</p>
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public interface USSocket {

    /**
     * 使用扁平插针连接电源。
     *
     * @return 连接结果描述
     */
    String connectWithFlatPins();

    /**
     * 获取该插座的标准电压。
     *
     * @return 电压值（如 "110V"）
     */
    String getVoltage();

    /**
     * 获取插座类型标识。
     *
     * @return 插座类型名称
     */
    String getSocketType();
}
