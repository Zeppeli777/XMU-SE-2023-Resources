/**
 * Flavor: 实现化角色 - 口味（加奶/加糖/什么都不加）
 * Bridge模式中的Implementor，定义口味的接口
 */
public abstract class Flavor {
    public abstract String add();
    public abstract String getName();
}
