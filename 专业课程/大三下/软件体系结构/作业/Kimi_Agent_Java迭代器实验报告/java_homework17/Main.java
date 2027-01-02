/**
 * Main: 测试类
 * 演示 Observer 模式：使用 JDK 的 Observable + Observer
 * 一个被观察者（RandomNumberGenerator），多个观察者
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Observer Pattern Demo =====\n");

        // 1. 创建被观察者（随机数生成器）
        RandomNumberGenerator generator = new RandomNumberGenerator();

        // 2. 创建多个观察者
        DigitObserver digit = new DigitObserver("DigitObserver");
        GraphObserver graph = new GraphObserver("GraphObserver");
        HexObserver hex = new HexObserver("HexObserver");
        BinaryObserver binary = new BinaryObserver("BinaryObserver");

        // 3. 注册观察者
        System.out.println("--- Step 1: Register all 4 observers ---");
        generator.addObserver(digit);
        generator.addObserver(graph);
        generator.addObserver(hex);
        generator.addObserver(binary);
        System.out.println("Observer count: " + generator.countObservers());

        // 4. 生成随机数并通知观察者
        System.out.println("\n--- Step 2: Generate 3 random numbers ---");
        generator.generate(3);

        // 5. 删除一个观察者
        System.out.println("\n--- Step 3: Remove HexObserver ---");
        generator.deleteObserver(hex);
        System.out.println("Observer count: " + generator.countObservers());

        // 6. 继续生成（HexObserver不再接收通知）
        System.out.println("\n--- Step 4: Generate 2 more numbers (without Hex) ---");
        generator.generate(2);

        // 7. 删除所有观察者
        System.out.println("\n--- Step 5: Remove all observers ---");
        generator.deleteObservers();
        System.out.println("Observer count: " + generator.countObservers());

        // 8. 生成但无观察者接收
        System.out.println("\n--- Step 6: Generate 1 number (no observers) ---");
        generator.generate(1);

        System.out.println("\n===== Demo Complete =====");
    }
}
