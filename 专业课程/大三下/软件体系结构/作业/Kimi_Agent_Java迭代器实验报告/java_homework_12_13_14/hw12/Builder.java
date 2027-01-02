/**
 * Builder: 抽象建造者
 * 定义了构建产品的各个步骤
 */
public abstract class Builder {
    public abstract void makeTitle(String title);
    public abstract void makeString(String str);
    public abstract void makeItems(String[] items);
    public abstract Object getResult();
}
