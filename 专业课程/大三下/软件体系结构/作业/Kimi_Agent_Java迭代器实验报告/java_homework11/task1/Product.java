/**
 * Product: 原型接口
 * 定义了使用方法和克隆方法
 */
public interface Product extends Cloneable {
    void use(String s);
    Product createClone();
}
