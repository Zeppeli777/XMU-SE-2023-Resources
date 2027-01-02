package framework;

/**
 * Factory: 抽象工厂类
 * 定义了创建产品的工厂方法
 * 具体的创建逻辑由子类（具体工厂）实现
 */
public abstract class Factory {

    /**
     * 创建产品的模板方法
     * 定义了产品创建的流程：create -> register -> 返回
     */
    public final Product create(String owner) {
        Product p = createProduct(owner);
        registerProduct(p);
        return p;
    }

    /**
     * 工厂方法：由具体子类实现产品的创建
     */
    protected abstract Product createProduct(String owner);

    /**
     * 注册产品：由具体子类实现产品的注册逻辑
     */
    protected abstract void registerProduct(Product product);
}
