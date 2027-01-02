package com.xmu.architecture.adapter;

/**
 * 双向适配器模式演示程序。
 *
 * <p>以国际旅行电源插座转换场景为背景，演示双向适配器模式的完整工作流程：
 * 欧洲圆头插座和美国扁头插座之间的双向转换。</p>
 *
 * <h3>演示场景</h3>
 * <ol>
 *   <li>场景一：欧标设备 → 美标插座（圆头转扁头）</li>
 *   <li>场景二：美标设备 → 欧标插座（扁头转圆头）</li>
 *   <li>场景三：双向同时工作（两个适配器实例）</li>
 *   <li>场景四：适配器能力自检</li>
 * </ol>
 *
 * @author XMU Software Architecture Course
 * @since 1.0.0
 */
public class Main {

    /** 控制台输出分隔线 */
    private static final String SEPARATOR = "\n" + "─".repeat(60);

    /**
     * 程序入口。
     *
     * @param args 命令行参数（未使用）
     */
    public static void main(String[] args) {
        System.out.println("╔══════════════════════════════════════════════════════╗");
        System.out.println("║    双向适配器模式演示 — 国际旅行电源插座转换       ║");
        System.out.println("║    Bidirectional Adapter Pattern Demo                ║");
        System.out.println("╚══════════════════════════════════════════════════════╝");

        demonstrateEUtoUS();
        demonstrateUStoEU();
        demonstrateBidirectional();
        demonstrateSelfCheck();

        System.out.println("\n 所有演示场景执行完毕。");
    }

    /**
     * 场景一：欧标设备适配到美标插座。
     *
     * <p>模拟你在欧洲买了一个吹风机（圆头），想在美国（扁头插座）使用。</p>
     */
    private static void demonstrateEUtoUS() {
        System.out.println(SEPARATOR);
        System.out.println("\n 场景一：欧标设备 → 美标插座（圆头转扁头）");
        System.out.println("  旅行场景：你在德国买了一台吹风机，带到美国酒店使用\n");

        // 创建一台欧标设备
        var hairDryer = new EuropeanDevice("博朗吹风机（德国购买）");
        System.out.println("1. 设备信息: " + hairDryer.getDeviceName());
        System.out.println("   插头类型: " + hairDryer.getSocketType());
        System.out.println("   额定电压: " + hairDryer.getVoltage());

        // 创建双向适配器，将欧标设备适配到美标插座
        var adapter = new BidirectionalSocketAdapter();
        adapter.connectEUDevice(hairDryer);

        System.out.println("\n2. 连接状态: " + adapter.getConnectedDeviceInfo());

        // 尝试直接接入美标插座（通过适配器）
        System.out.println("\n3. 插入美标插座:");
        System.out.println("   " + adapter.connectWithFlatPins().replace("\n", "\n   "));
    }

    /**
     * 场景二：美标设备适配到欧标插座。
     *
     * <p>模拟你在美国买了一个笔记本电脑充电器（扁头），想在欧洲（圆头插座）使用。</p>
     */
    private static void demonstrateUStoEU() {
        System.out.println(SEPARATOR);
        System.out.println("\n 场景二：美标设备 → 欧标插座（扁头转圆头）");
        System.out.println("  旅行场景：你在美国买了一台 MacBook，带到德国酒店使用\n");

        // 创建一台美标设备
        var macbook = new USDevice("MacBook Pro 充电器（美国购买）");
        System.out.println("1. 设备信息: " + macbook.getDeviceName());
        System.out.println("   插头类型: " + macbook.getSocketType());
        System.out.println("   额定电压: " + macbook.getVoltage());

        // 创建双向适配器，将美标设备适配到欧标插座
        var adapter = new BidirectionalSocketAdapter();
        adapter.connectUSDevice(macbook);

        System.out.println("\n2. 连接状态: " + adapter.getConnectedDeviceInfo());

        // 尝试直接接入欧标插座（通过适配器）
        System.out.println("\n3. 插入欧标插座:");
        System.out.println("   " + adapter.connectWithRoundPins().replace("\n", "\n   "));
    }

    /**
     * 场景三：双向同时工作。
     *
     * <p>展示同一个适配器类型可以同时处理两个方向的适配需求。
     * 使用两个适配器实例，分别处理欧→美和美→欧的转换。</p>
     */
    private static void demonstrateBidirectional() {
        System.out.println(SEPARATOR);
        System.out.println("\n 场景三：双向同时工作（两路并行转换）");
        System.out.println("  旅行场景：你的国际旅行套装中包含两个双向适配器\n");

        // 欧标设备
        var euKettle = new EuropeanDevice("飞利浦电热水壶（欧标）");
        // 美标设备
        var usShaver = new USDevice("飞利浦电动剃须刀（美标）");

        // 适配器1：欧→美
        var adapter1 = new BidirectionalSocketAdapter();
        adapter1.connectEUDevice(euKettle);

        // 适配器2：美→欧
        var adapter2 = new BidirectionalSocketAdapter();
        adapter2.connectUSDevice(usShaver);

        System.out.println("适配器1: " + adapter1.getConnectedDeviceInfo());
        System.out.println("\n插入美标插座:");
        System.out.println("   " + adapter1.connectWithFlatPins().replace("\n", "\n   "));

        System.out.println("\n适配器2: " + adapter2.getConnectedDeviceInfo());
        System.out.println("\n插入欧标插座:");
        System.out.println("   " + adapter2.connectWithRoundPins().replace("\n", "\n   "));
    }

    /**
     * 场景四：适配器能力自检。
     *
     * <p>演示双向适配器在不同状态下的 self-check 能力，
     * 包括空闲状态和连接状态。</p>
     */
    private static void demonstrateSelfCheck() {
        System.out.println(SEPARATOR);
        System.out.println("\n 场景四：适配器能力自检");
        System.out.println("  场景：出发前检查适配器是否正常工作\n");

        // 空闲状态自检
        System.out.println("--- 状态1：刚开箱（未连接任何设备）---");
        var emptyAdapter = new BidirectionalSocketAdapter();
        System.out.println(emptyAdapter.selfCheck());

        // 连接设备后自检
        System.out.println("\n--- 状态2：连接欧标设备后 ---");
        var camera = new EuropeanDevice("索尼相机充电器（欧标）");
        emptyAdapter.connectEUDevice(camera);
        System.out.println(emptyAdapter.selfCheck());

        // 切换连接后自检
        System.out.println("\n--- 状态3：切换为美标设备后 ---");
        var phone = new USDevice("iPhone 充电器（美标）");
        emptyAdapter.connectUSDevice(phone);
        System.out.println(emptyAdapter.selfCheck());
    }
}
