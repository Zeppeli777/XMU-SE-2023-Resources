package com.xmu.architecture.adapter;

/**
 * 美国电器设备（扁头插头）。
 *
 * <p>模拟一个使用美国标准扁平插针的电器设备，例如在美国购买的笔记本电脑充电器。
 * 该类只能直接接入 {@link USSocket} 接口。</p>
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public class USDevice implements USSocket {

    private final String deviceName;

    /**
     * 构造一台美国电器设备。
     *
     * @param deviceName 设备名称
     */
    public USDevice(String deviceName) {
        this.deviceName = deviceName;
    }

    /**
     * {@inheritDoc}
     *
     * <p>美标设备的扁平插针尺寸为 6.35mm × 1.52mm，间距 12.7mm。</p>
     */
    @Override
    public String connectWithFlatPins() {
        return String.format("[%s] 使用扁平插针（6.35mm×1.52mm）接入电源 ✓", deviceName);
    }

    @Override
    public String getVoltage() {
        return "110V";
    }

    @Override
    public String getSocketType() {
        return "美标 Type-A（扁头两脚）";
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
