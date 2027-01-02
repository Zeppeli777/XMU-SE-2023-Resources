/**
 * HaierTV: 具体产品 - 海尔电视机
 */
public class HaierTV extends Television {

    public HaierTV() {
        this.brand = "Haier";
        this.price = 2999.0;
    }

    @Override
    public void turnOn() {
        System.out.println("海尔电视机开机 - 欢迎使用海尔智能系统");
    }

    @Override
    public void turnOff() {
        System.out.println("海尔电视机关机");
    }

    @Override
    public void display() {
        System.out.println("海尔电视机显示画面 - 4K超清画质");
    }
}
