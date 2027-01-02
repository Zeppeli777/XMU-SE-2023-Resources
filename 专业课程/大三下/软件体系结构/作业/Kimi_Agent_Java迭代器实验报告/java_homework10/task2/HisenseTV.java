/**
 * HisenseTV: 具体产品 - 海信电视机
 */
public class HisenseTV extends Television {

    public HisenseTV() {
        this.brand = "Hisense";
        this.price = 3499.0;
    }

    @Override
    public void turnOn() {
        System.out.println("海信电视机开机 - 欢迎使用海信VIDAA系统");
    }

    @Override
    public void turnOff() {
        System.out.println("海信电视机关机");
    }

    @Override
    public void display() {
        System.out.println("海信电视机显示画面 - ULED量子点显示");
    }
}
