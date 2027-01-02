/**
 * Cup: 抽象化角色 - 杯子
 * Bridge模式中的Abstraction，定义杯子的接口
 * 杯子可以与任意口味组合
 */
public abstract class Cup {
    protected Flavor flavor;

    public Cup(Flavor flavor) {
        this.flavor = flavor;
    }

    public void setFlavor(Flavor flavor) {
        this.flavor = flavor;
    }

    public abstract String getSize();

    /**
     * 制作饮料：杯子大小 + 口味 = 完整饮料
     */
    public void makeDrink() {
        System.out.println("Making a " + getSize() + " drink with " + flavor.getName() + ":");
        System.out.println("  - Cup size: " + getSize());
        System.out.println("  - " + flavor.add());
        System.out.println("  >> Your drink is ready!");
    }
}
