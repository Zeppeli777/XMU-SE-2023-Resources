import java.util.ArrayList;
import java.util.List;

/**
 * DocumentTemplate: 文档模板类
 * Prototype模式的应用：通过克隆文档模板来快速创建新文档
 * 演示深克隆在实际场景中的应用
 */
public class DocumentTemplate implements Cloneable {
    private String templateName;
    private String title;
    private String content;
    private List<String> sections;  // 引用类型：章节列表
    private Author author;          // 引用类型：作者信息

    public DocumentTemplate(String templateName, String title, String content,
                            List<String> sections, Author author) {
        this.templateName = templateName;
        this.title = title;
        this.content = content;
        this.sections = sections;
        this.author = author;
    }

    // Getters and Setters
    public String getTemplateName() { return templateName; }
    public void setTemplateName(String name) { this.templateName = name; }
    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }
    public String getContent() { return content; }
    public void setContent(String content) { this.content = content; }
    public List<String> getSections() { return sections; }
    public void setSections(List<String> sections) { this.sections = sections; }
    public Author getAuthor() { return author; }
    public void setAuthor(Author author) { this.author = author; }

    /**
     * 浅克隆 - 快速复制，但共享引用类型
     */
    @Override
    public DocumentTemplate clone() {
        try {
            return (DocumentTemplate) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }

    /**
     * 深克隆 - 完全独立的副本
     */
    public DocumentTemplate deepClone() {
        try {
            DocumentTemplate cloned = (DocumentTemplate) super.clone();
            // 深克隆引用类型字段
            cloned.sections = new ArrayList<>(this.sections);
            cloned.author = this.author.clone();
            return cloned;
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }

    @Override
    public String toString() {
        return "DocumentTemplate{template='" + templateName + "', title='" + title + "', " +
               "sections=" + sections + ", author=" + author + "}";
    }
}
