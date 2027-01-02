import framework.Factory;
import framework.Product;
import idcard.IDCardFactory;
import tv.TVFactory;

/**
 * Main: 测试类
 * 演示Factory Method模式：
 * - 使用IDCardFactory创建IDCard
 * - 使用TVFactory创建TV（新增的具体工厂和产品）
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Factory Method Pattern Demo =====\n");

        // 1. 使用IDCardFactory（原始例子）
        System.out.println("--- [1] IDCardFactory (Original Example) ---");
        Factory factory1 = new IDCardFactory();
        Product card1 = factory1.create("Alice");
        Product card2 = factory1.create("Bob");
        Product card3 = factory1.create("Charlie");
        card1.use();
        card2.use();
        card3.use();
        System.out.println("IDCard owners: " + ((IDCardFactory)factory1).getOwners());

        System.out.println();

        // 2. 使用TVFactory（新增的具体工厂和具体产品）
        System.out.println("--- [2] TVFactory (New Concrete Factory & Product) ---");
        Factory factory2 = new TVFactory("Haier");
        Product tv1 = factory2.create("Alice");
        Product tv2 = factory2.create("Bob");
        tv1.use();
        tv2.use();
        System.out.println("TV owners: " + ((TVFactory)factory2).getOwners());

        System.out.println();

        // 3. 展示不同的TV品牌工厂
        System.out.println("--- [3] Multiple TV Brand Factories ---");
        Factory haierFactory = new TVFactory("Haier");
        Factory hisenseFactory = new TVFactory("Hisense");
        Factory tclFactory = new TVFactory("TCL");

        Product haierTV = haierFactory.create("Tom");
        Product hisenseTV = hisenseFactory.create("Jerry");
        Product tclTV = tclFactory.create("Spike");

        haierTV.use();
        hisenseTV.use();
        tclTV.use();

        System.out.println("\n===== Demo Complete =====");
    }
}
