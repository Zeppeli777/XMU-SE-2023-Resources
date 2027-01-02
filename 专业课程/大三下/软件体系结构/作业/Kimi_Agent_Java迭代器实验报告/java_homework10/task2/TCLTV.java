/**
 * TCLTV: 具体产品 - TCL电视机
 */
public class TCLTV extends Television {

    public TCLTV() {
        this.brand = "TCL";
        this.price = 2599.0;
    }

    @Override
    public void turnOn() {
        System.out.println("TCL电视机开机 - 欢迎使用TCL雷鸟系统");
    }

    @Override
    public void turnOff() {
        System.out.println("TCL电视机关机");
    }

    @Override
    public void display() {
        System.out.println("TCL电视机显示画面 - Mini LED背光技术");
    }
}
