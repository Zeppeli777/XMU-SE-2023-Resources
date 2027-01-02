/**
 * TextBuilder: 具体建造者 - 纯文本格式
 */
public class TextBuilder extends Builder {
    private StringBuffer buffer = new StringBuffer();

    @Override
    public void makeTitle(String title) {
        buffer.append("====================\n");
        buffer.append("[" + title + "]\n");
        buffer.append("\n");
    }

    @Override
    public void makeString(String str) {
        buffer.append("■ " + str + "\n");
        buffer.append("\n");
    }

    @Override
    public void makeItems(String[] items) {
        for (int i = 0; i < items.length; i++) {
            buffer.append("  · " + items[i] + "\n");
        }
        buffer.append("\n");
    }

    @Override
    public Object getResult() {
        buffer.append("====================\n");
        return buffer.toString();
    }
}
