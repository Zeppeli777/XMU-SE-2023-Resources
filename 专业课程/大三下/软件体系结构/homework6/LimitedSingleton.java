import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * 任务2：可变用例数目的单例模式（有限多例）
 * 核心要点：
 * 1. 不再限制只能创建1个实例，而是可以配置实例数量
 * 2. 用集合存储固定数量的实例
 * 3. 支持轮询和随机两种策略返回实例
 */
public class LimitedSingleton {
    // 存储所有实例的集合
    private static final List<LimitedSingleton> instances = new ArrayList<>();
    // 最大实例数量
    private static int maxInstances;
    // 轮询策略的计数器
    private static int roundRobinCounter = 0;
    // Random实例用于随机策略
    private static final Random random = new Random();

    // 实例编号（用于区分不同实例）
    private final int instanceNumber;

    // 私有构造函数，防止外部直接创建实例
    private LimitedSingleton(int instanceNumber) {
        this.instanceNumber = instanceNumber;
        System.out.println("LimitedSingleton 实例[" + instanceNumber + "] 被创建！");
    }

    /**
     * 配置最大实例数量（必须在使用前调用）
     * @param maxInstances 最大实例数量
     */
    public static void configure(int maxInstances) {
        if (maxInstances <= 0) {
            throw new IllegalArgumentException("实例数量必须大于0");
        }
        LimitedSingleton.maxInstances = maxInstances;
        // 清空现有实例
        instances.clear();
        // 预创建指定数量的实例
        for (int i = 0; i < maxInstances; i++) {
            instances.add(new LimitedSingleton(i + 1));
        }
        roundRobinCounter = 0;
        System.out.println("已配置最大实例数量为: " + maxInstances + "\n");
    }

    /**
     * 获取实例（默认使用轮询策略）
     * @return 一个实例
     */
    public static LimitedSingleton getInstance() {
        return getInstance(Strategy.ROUND_ROBIN);
    }

    /**
     * 根据策略获取实例
     * @param strategy 获取策略（轮询或随机）
     * @return 一个实例
     */
    public static LimitedSingleton getInstance(Strategy strategy) {
        if (instances.isEmpty()) {
            throw new IllegalStateException("请先调用configure()方法配置实例数量");
        }

        switch (strategy) {
            case ROUND_ROBIN:
                // 轮询策略：依次遍历每个实例
                roundRobinCounter = (roundRobinCounter + 1) % instances.size();
                return instances.get(roundRobinCounter);

            case RANDOM:
                // 随机策略：随机返回一个实例
                return instances.get(random.nextInt(instances.size()));

            default:
                return instances.get(0);
        }
    }

    // 实例方法
    public void showMessage() {
        System.out.println("这是 LimitedSingleton 实例[" + instanceNumber + "] 的方法！");
    }

    // 获取实例编号
    public int getInstanceNumber() {
        return instanceNumber;
    }

    // 获取当前实例数量
    public static int getCurrentInstanceCount() {
        return instances.size();
    }

    // 策略枚举
    public enum Strategy {
        ROUND_ROBIN,  // 轮询策略
        RANDOM         // 随机策略
    }

    public static void main(String[] args) {
        System.out.println("=== 任务2：可变用例数目的单例模式（有限多例）测试 ===\n");

        // ===== 测试1：配置3个实例 =====
        System.out.println("【测试1】配置3个实例，轮询策略");
        LimitedSingleton.configure(3);

        System.out.println("\n--- 轮询策略测试 ---");
        System.out.println("当前实例总数: " + LimitedSingleton.getCurrentInstanceCount());
        System.out.println("连续获取5个实例（轮询）:");
        for (int i = 0; i < 5; i++) {
            LimitedSingleton instance = LimitedSingleton.getInstance(Strategy.ROUND_ROBIN);
            System.out.println("  第" + (i + 1) + "次: 实例[" + instance.getInstanceNumber() + "], HashCode: " + instance.hashCode());
        }

        // ===== 测试2：随机策略 =====
        System.out.println("\n--- 随机策略测试 ---");
        System.out.println("连续获取10个实例（随机）:");
        for (int i = 0; i < 10; i++) {
            LimitedSingleton instance = LimitedSingleton.getInstance(Strategy.RANDOM);
            System.out.println("  第" + (i + 1) + "次: 实例[" + instance.getInstanceNumber() + "], HashCode: " + instance.hashCode());
        }

        // ===== 测试3：验证实例总数不超过配置值 =====
        System.out.println("\n--- 验证实例数量限制 ---");
        System.out.println("配置的实例数量: 3");
        System.out.println("实际可用实例数量: " + LimitedSingleton.getCurrentInstanceCount());
        System.out.println("无论获取多少次，实例总数始终为3，不会超过配置值！");

        // ===== 测试4：配置2个实例 =====
        System.out.println("\n【测试2】重新配置为2个实例");
        LimitedSingleton.configure(2);
        System.out.println("当前实例总数: " + LimitedSingleton.getCurrentInstanceCount());
        System.out.println("连续获取6个实例（轮询）:");
        for (int i = 0; i < 6; i++) {
            LimitedSingleton instance = LimitedSingleton.getInstance(Strategy.ROUND_ROBIN);
            System.out.println("  第" + (i + 1) + "次: 实例[" + instance.getInstanceNumber() + "]");
        }

        System.out.println("\n=== 测试完成 ===");
        System.out.println("\n结论：有限多例模式允许配置多个实例，但总数始终受控，");
        System.out.println("     兼顾了单例模式的控制和多例模式的灵活性！");
    }
}