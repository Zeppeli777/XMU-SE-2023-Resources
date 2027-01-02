/**
 * Director: 指挥者
 * 使用Builder接口来构建产品
 * 隔离了客户与具体的构建过程
 */
public class Director {
    private Builder builder;

    public Director(Builder builder) {
        this.builder = builder;
    }

    public void construct() {
        builder.makeTitle("Greeting");
        builder.makeString("From morning to afternoon");
        builder.makeItems(new String[]{"Good morning.", "Good afternoon."});
        builder.makeString("In the evening");
        builder.makeItems(new String[]{"Good evening.", "Good night.", "Bye."});
    }
}
