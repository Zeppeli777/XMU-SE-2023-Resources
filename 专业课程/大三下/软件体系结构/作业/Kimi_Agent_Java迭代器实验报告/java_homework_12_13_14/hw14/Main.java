/**
 * Main: 测试类
 * Bridge模式演示：饮料杯子(大/中/小) × 口味(加奶/加糖/什么都不加)
 * 两个独立维度可以任意组合
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Bridge Pattern: Drink Cup =====\n");

        // 创建所有口味
        Flavor milk = new MilkFlavor();
        Flavor sugar = new SugarFlavor();
        Flavor plain = new PlainFlavor();

        // 创建所有杯子
        Cup smallMilk = new SmallCup(milk);
        Cup smallSugar = new SmallCup(sugar);
        Cup smallPlain = new SmallCup(plain);

        Cup mediumMilk = new MediumCup(milk);
        Cup mediumSugar = new MediumCup(sugar);
        Cup mediumPlain = new MediumCup(plain);

        Cup largeMilk = new LargeCup(milk);
        Cup largeSugar = new LargeCup(sugar);
        Cup largePlain = new LargeCup(plain);

        // 制作所有组合的饮料（3 × 3 = 9种）
        System.out.println("--- All 3×3 Combinations ---\n");

        smallMilk.makeDrink();
        System.out.println();
        smallSugar.makeDrink();
        System.out.println();
        smallPlain.makeDrink();
        System.out.println();

        mediumMilk.makeDrink();
        System.out.println();
        mediumSugar.makeDrink();
        System.out.println();
        mediumPlain.makeDrink();
        System.out.println();

        largeMilk.makeDrink();
        System.out.println();
        largeSugar.makeDrink();
        System.out.println();
        largePlain.makeDrink();
        System.out.println();

        // 动态切换口味演示
        System.out.println("--- Dynamic Flavor Switch ---");
        Cup myCup = new MediumCup(new MilkFlavor());
        myCup.makeDrink();
        System.out.println("\n  -> Switching flavor...\n");
        myCup.setFlavor(new SugarFlavor());
        myCup.makeDrink();
        System.out.println("\n  -> Switching flavor again...\n");
        myCup.setFlavor(new PlainFlavor());
        myCup.makeDrink();

        System.out.println("\n===== Demo Complete =====");
    }
}
