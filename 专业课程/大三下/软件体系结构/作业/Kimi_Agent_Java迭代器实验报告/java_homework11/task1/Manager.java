import java.util.HashMap;
import java.util.Map;

/**
 * Manager: 原型管理器
 * 负责注册和克隆原型对象
 * 不依赖于任何具体的产品类名
 */
public class Manager {
    private Map<String, Product> showcase = new HashMap<>();

    public void register(String name, Product prototype) {
        showcase.put(name, prototype);
    }

    public Product create(String protoname) {
        Product p = showcase.get(protoname);
        return p.createClone();
    }
}
