package com.xmu.architecture.adapter;

/**
 * 双向电源插座适配器。
 *
 * <p>同时实现 {@link EuropeanSocket} 和 {@link USSocket} 接口，
 * 能够在欧洲圆头插座和美国扁头插座之间进行双向转换。
 * 这是"双向适配器模式"（Bidirectional Adapter Pattern）的核心实现。</p>
 *
 * <h3>工作原理</h3>
 * <ul>
 *   <li>当作为 {@link EuropeanSocket} 使用时：将美标设备适配到欧标插座</li>
 *   <li>当作为 {@link USSocket} 使用时：将欧标设备适配到美标插座</li>
 *   <li>同时持有两边的设备引用，实现双向透明转换</li>
 * </ul>
 *
 * <h3>电压转换</h3>
 * 适配器还模拟了基本的电压转换功能：
 * 欧标 220V ↔ 美标 110V，提醒用户是否需要变压器。
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public class BidirectionalSocketAdapter implements EuropeanSocket, USSocket {

    /** 被适配的美标设备（当适配器扮演欧标插座角色时使用） */
    private USSocket usDevice;

    /** 被适配的欧标设备（当适配器扮演美标插座角色时使用） */
    private EuropeanSocket euDevice;

    /** 当前工作方向：EU_TO_US 表示欧标→美标，US_TO_EU 表示美标→欧标 */
    private Direction currentDirection;

    /**
     * 适配方向枚举。
     *
     * <p>EU_TO_US：将欧洲设备适配到美国插座（圆头转扁头）
     * <br>US_TO_EU：将美国设备适配到欧洲插座（扁头转圆头）</p>
     */
    public enum Direction {
        /** 欧标设备 → 美标插座 */
        EU_TO_US("欧标 → 美标"),
        /** 美标设备 → 欧标插座 */
        US_TO_EU("美标 → 欧标");

        private final String label;

        Direction(String label) {
            this.label = label;
        }

        /**
         * 获取方向的文本描述。
         *
         * @return 方向的文本描述
         */
        public String getLabel() {
            return label;
        }
    }

    /**
     * 构造双向适配器，初始不连接任何设备。
     */
    public BidirectionalSocketAdapter() {
        this.usDevice = null;
        this.euDevice = null;
        this.currentDirection = null;
    }

    /**
     * 连接一个美标设备，适配为欧标插座可用。
     *
     * @param device 美标电器设备
     */
    public void connectUSDevice(USSocket device) {
        this.usDevice = device;
        this.euDevice = null;
        this.currentDirection = Direction.US_TO_EU;
    }

    /**
     * 连接一个欧标设备，适配为美标插座可用。
     *
     * @param device 欧标电器设备
     */
    public void connectEUDevice(EuropeanSocket device) {
        this.euDevice = device;
        this.usDevice = null;
        this.currentDirection = Direction.EU_TO_US;
    }

    // ==================== EuropeanSocket 接口实现 ====================

    /**
     * {@inheritDoc}
     *
     * <p>当适配器被当作欧标插座使用时，内部将美标设备的扁平插针
     * 转换为圆形插针的物理连接。同时进行 110V→220V 升压转换提示。</p>
     */
    @Override
    public String connectWithRoundPins() {
        if (usDevice == null) {
            return "[适配器] 错误：未连接任何美标设备，无法提供欧标圆头输出";
        }
        var result = new StringBuilder();
        result.append("[适配器] 物理转换：扁头→圆头（机械结构适配）\n");
        result.append("[适配器] 电压转换：110V→220V（内置升压变压器）\n");
        result.append("[适配器] 已为欧标插座提供圆头接口\n");
        result.append("  └─ 下游设备: ").append(usDevice.connectWithFlatPins());
        return result.toString();
    }

    @Override
    public String getVoltage() {
        return "220V（经适配器升压）";
    }

    @Override
    public String getSocketType() {
        return "双向适配器（欧标圆头侧）";
    }

    // ==================== USSocket 接口实现 ====================

    /**
     * {@inheritDoc}
     *
     * <p>当适配器被当作美标插座使用时，内部将欧标设备的圆形插针
     * 转换为扁平插针的物理连接。同时进行 220V→110V 降压转换提示。</p>
     */
    @Override
    public String connectWithFlatPins() {
        if (euDevice == null) {
            return "[适配器] 错误：未连接任何欧标设备，无法提供美标扁头输出";
        }
        var result = new StringBuilder();
        result.append("[适配器] 物理转换：圆头→扁头（机械结构适配）\n");
        result.append("[适配器] 电压转换：220V→110V（内置降压变压器）\n");
        result.append("[适配器] 已为美标插座提供扁头接口\n");
        result.append("  └─ 下游设备: ").append(euDevice.connectWithRoundPins());
        return result.toString();
    }

    // ==================== 能力自检方法 ====================

    /**
     * 自检当前适配器的连接状态和能力。
     *
     * <p>返回适配器当前连接的设备、工作方向和转换能力，
     * 用于在使用前确认适配器是否处于可用状态。</p>
     *
     * @return 自检结果的多行描述
     */
    public String selfCheck() {
        var sb = new StringBuilder();
        sb.append("========== 适配器自检 ==========\n");
        sb.append("适配器型号: BidirectionalSocketAdapter v1.0\n");

        if (currentDirection == null) {
            sb.append("当前状态: 空闲（未连接任何设备）\n");
        } else {
            sb.append("工作方向: ").append(currentDirection.getLabel()).append("\n");
            if (usDevice != null) {
                sb.append("已连接美标设备: ").append(usDevice.getSocketType()).append("\n");
                sb.append("设备电压: ").append(usDevice.getVoltage()).append("\n");
                sb.append("输出能力: 提供欧标圆头接口（220V 升压输出）\n");
            }
            if (euDevice != null) {
                sb.append("已连接欧标设备: ").append(euDevice.getSocketType()).append("\n");
                sb.append("设备电压: ").append(euDevice.getVoltage()).append("\n");
                sb.append("输出能力: 提供美标扁头接口（110V 降压输出）\n");
            }
        }

        sb.append("支持转换: 欧标 ↔ 美标 双向\n");
        sb.append("电压范围: 110V ~ 220V\n");
        sb.append("================================");
        return sb.toString();
    }

    /**
     * 获取当前连接的设备信息。
     *
     * @return 设备描述，未连接时返回提示信息
     */
    public String getConnectedDeviceInfo() {
        if (usDevice != null) {
            return "美标设备 → 适配器 → 欧标插座 (" + usDevice.getVoltage() + " → 220V)";
        }
        if (euDevice != null) {
            return "欧标设备 → 适配器 → 美标插座 (" + euDevice.getVoltage() + " → 110V)";
        }
        return "无设备连接";
    }
}
