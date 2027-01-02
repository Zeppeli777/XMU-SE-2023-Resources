package tv;

import framework.Factory;
import framework.Product;
import java.util.ArrayList;
import java.util.List;

/**
 * TVFactory: 具体工厂 - 电视机工厂
 * 新增的具体工厂，负责创建和注册TV产品
 */
public class TVFactory extends Factory {
    private List<String> owners = new ArrayList<>();
    private String brand;

    public TVFactory(String brand) {
        this.brand = brand;
    }

    @Override
    protected Product createProduct(String owner) {
        return new TV(owner, brand);
    }

    @Override
    protected void registerProduct(Product product) {
        owners.add(((TV)product).getOwner());
    }

    public List<String> getOwners() {
        return owners;
    }

    public String getBrand() {
        return brand;
    }
}
