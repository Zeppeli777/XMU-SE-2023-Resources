package idcard;

import framework.Product;

/**
 * IDCard: 具体产品 - 身份证
 * 实现了Product抽象类
 */
public class IDCard extends Product {
    private String owner;

    IDCard(String owner) {
        System.out.println("制作 " + owner + " 的ID卡");
        this.owner = owner;
    }

    @Override
    public void use() {
        System.out.println("使用 " + owner + " 的ID卡");
    }

    public String getOwner() {
        return owner;
    }
}
