/**
 * Main: 测试类
 * 演示Builder模式：同样的构建过程，不同的表示
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Builder Pattern Demo =====\n");

        // 1. TextBuilder（原始 - 纯文本格式）
        System.out.println("--- [1] TextBuilder ---");
        TextBuilder textBuilder = new TextBuilder();
        Director director1 = new Director(textBuilder);
        director1.construct();
        String result1 = (String) textBuilder.getResult();
        System.out.println(result1);

        // 2. HTMLBuilder（原始 - HTML格式）
        System.out.println("--- [2] HTMLBuilder ---");
        HTMLBuilder htmlBuilder = new HTMLBuilder("Greeting.html");
        Director director2 = new Director(htmlBuilder);
        director2.construct();
        String filename = (String) htmlBuilder.getResult();
        System.out.println("HTML file: " + filename);
        System.out.println(htmlBuilder.getHTMLContent());

        // 3. MarkdownBuilder（新增 - Markdown格式）
        System.out.println("--- [3] MarkdownBuilder (NEW) ---");
        MarkdownBuilder mdBuilder = new MarkdownBuilder();
        Director director3 = new Director(mdBuilder);
        director3.construct();
        String result3 = (String) mdBuilder.getResult();
        System.out.println(result3);

        System.out.println("===== Demo Complete =====");
    }
}
