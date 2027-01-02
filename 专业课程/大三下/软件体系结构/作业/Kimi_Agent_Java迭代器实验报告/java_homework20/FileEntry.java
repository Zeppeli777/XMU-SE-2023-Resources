public class FileEntry extends Entry {
    private String content;

    public FileEntry(String name, int size) {
        super(name, size);
        this.content = "";
    }

    public FileEntry(String name, String content) {
        super(name, content.length());
        this.content = content;
    }

    public String getContent() {
        return content;
    }

    @Override
    public void printList(String prefix) {
        System.out.println(prefix + "/" + this);
    }
}
