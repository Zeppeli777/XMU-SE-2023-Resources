import factory.Factory;
import factory.Link;
import factory.Page;
import factory.Tray;

/**
 * Main: 测试类
 * Abstract Factory模式：使用ListFactory创建HTML页面
 * 其他应用：使用TableFactory创建表格格式的HTML页面
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Abstract Factory Pattern Demo =====\n");

        // 使用ListFactory创建List格式的HTML页面
        System.out.println("--- [1] ListFactory ---");
        Factory factory = Factory.getFactory("listfactory.ListFactory");

        Link people = factory.createLink("People", "http://example.com/people");
        Link google = factory.createLink("Google", "http://www.google.com");
        Link yahoo = factory.createLink("Yahoo!", "http://www.yahoo.com");
        Link baidu = factory.createLink("Baidu", "http://www.baidu.com");

        Tray searchTray = factory.createTray("Search Engines");
        searchTray.add(google);
        searchTray.add(yahoo);
        searchTray.add(baidu);

        Page page = factory.createPage("LinkPage", "XMU");
        page.add(people);
        page.add(searchTray);

        String html = page.makeHTML();
        System.out.println(html);

        System.out.println("\n===== Demo Complete =====");
    }
}
