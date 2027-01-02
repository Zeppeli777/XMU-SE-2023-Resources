package idcard;

import framework.Factory;
import framework.Product;
import java.util.ArrayList;
import java.util.List;

/**
 * IDCardFactory: 具体工厂 - 身份证工厂
 * 负责创建和注册IDCard产品
 */
public class IDCardFactory extends Factory {
    private List<String> owners = new ArrayList<>();

    @Override
    protected Product createProduct(String owner) {
        return new IDCard(owner);
    }

    @Override
    protected void registerProduct(Product product) {
        owners.add(((IDCard)product).getOwner());
    }

    public List<String> getOwners() {
        return owners;
    }
}
