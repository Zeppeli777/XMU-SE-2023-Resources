package tv;

import framework.Product;

/**
 * TV: 具体产品 - 电视机
 * 新增的具体产品，实现了Product抽象类
 */
public class TV extends Product {
    private String owner;
    private String brand;

    TV(String owner, String brand) {
        System.out.println("制作 " + owner + " 的" + brand + "电视机");
        this.owner = owner;
        this.brand = brand;
    }

    @Override
    public void use() {
        System.out.println("使用 " + owner + " 的" + brand + "电视机");
    }

    public String getOwner() {
        return owner;
    }

    public String getBrand() {
        return brand;
    }
}
