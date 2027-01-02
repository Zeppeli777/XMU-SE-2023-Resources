/**
 * TVFactory: 抽象工厂类
 */
public abstract class TVFactory {

    /**
     * 工厂方法：由具体子类实现
     */
    public abstract Television createTV();

    /**
     * 测试电视机的模板方法
     */
    public void testTV() {
        Television tv = createTV();
        System.out.println("品牌: " + tv.getBrand());
        System.out.println("价格: " + tv.getPrice() + "元");
        tv.turnOn();
        tv.display();
        tv.turnOff();
    }
}
