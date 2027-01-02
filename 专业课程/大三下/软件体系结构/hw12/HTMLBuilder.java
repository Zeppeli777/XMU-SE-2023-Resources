/**
 * HTMLBuilder: 具体建造者 - HTML格式
 */
public class HTMLBuilder extends Builder {
    private String filename;
    private StringBuffer buffer = new StringBuffer();

    public HTMLBuilder(String filename) {
        this.filename = filename;
    }

    @Override
    public void makeTitle(String title) {
        filename = title + ".html";
        buffer.append("<html><head><title>" + title + "</title></head><body>\n");
        buffer.append("<h1>" + title + "</h1>\n");
    }

    @Override
    public void makeString(String str) {
        buffer.append("<p>" + str + "</p>\n");
    }

    @Override
    public void makeItems(String[] items) {
        buffer.append("<ul>\n");
        for (int i = 0; i < items.length; i++) {
            buffer.append("<li>" + items[i] + "</li>\n");
        }
        buffer.append("</ul>\n");
    }

    @Override
    public Object getResult() {
        buffer.append("</body></html>\n");
        return filename;
    }

    public String getHTMLContent() {
        return buffer.toString();
    }
}
