/**
 * Television: 抽象产品类 - 电视机
 */
public abstract class Television {
    protected String brand;
    protected double price;

    public abstract void turnOn();
    public abstract void turnOff();
    public abstract void display();

    public String getBrand() {
        return brand;
    }

    public double getPrice() {
        return price;
    }
}
