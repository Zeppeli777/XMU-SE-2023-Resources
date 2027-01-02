package com.xmu.architecture.adapter;

/**
 * 欧洲电器设备（圆头插头）。
 *
 * <p>模拟一个使用欧洲标准圆形插针的电器设备，例如在德国购买的吹风机。
 * 该类只能直接接入 {@link EuropeanSocket} 接口。</p>
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public class EuropeanDevice implements EuropeanSocket {

    private final String deviceName;

    /**
     * 构造一台欧洲电器设备。
     *
     * @param deviceName 设备名称
     */
    public EuropeanDevice(String deviceName) {
        this.deviceName = deviceName;
    }

    /**
     * {@inheritDoc}
     *
     * <p>欧洲设备的圆形插针直径为 4.0mm，间距 19mm。</p>
     */
    @Override
    public String connectWithRoundPins() {
        return String.format("[%s] 使用圆形插针（Φ4.0mm）接入电源 ✓", deviceName);
    }

    @Override
    public String getVoltage() {
        return "220V";
    }

    @Override
    public String getSocketType() {
        return "欧标 Type-C（圆头两脚）";
    }

    /**
     * 获取设备名称。
     *
     * @return 设备名称
     */
    public String getDeviceName() {
        return deviceName;
    }
}
