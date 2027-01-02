/**
 * Main: 测试类
 * 演示工厂方法模式在电视机工厂中的应用
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== TV Factory Method Pattern Demo =====\n");

        // 海尔电视机工厂
        System.out.println("--- [1] Haier TV Factory ---");
        TVFactory haierFactory = new HaierTVFactory();
        Television haierTV = haierFactory.createTV();
        haierTV.turnOn();
        haierTV.display();
        haierTV.turnOff();
        System.out.println();

        // 海信电视机工厂
        System.out.println("--- [2] Hisense TV Factory ---");
        TVFactory hisenseFactory = new HisenseTVFactory();
        Television hisenseTV = hisenseFactory.createTV();
        hisenseTV.turnOn();
        hisenseTV.display();
        hisenseTV.turnOff();
        System.out.println();

        // TCL电视机工厂
        System.out.println("--- [3] TCL TV Factory ---");
        TVFactory tclFactory = new TCLTVFactory();
        Television tclTV = tclFactory.createTV();
        tclTV.turnOn();
        tclTV.display();
        tclTV.turnOff();
        System.out.println();

        // 使用模板方法统一测试
        System.out.println("--- [4] Unified Test via Template Method ---");
        TVFactory[] factories = {
            new HaierTVFactory(),
            new HisenseTVFactory(),
            new TCLTVFactory()
        };

        for (TVFactory factory : factories) {
            System.out.println();
            factory.testTV();
        }

        System.out.println("\n===== Demo Complete =====");
    }
}
