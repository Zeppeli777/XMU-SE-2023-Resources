import java.util.Arrays;

/**
 * Main: 测试类
 * 演示Prototype模式在文档模板克隆中的应用
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Prototype Pattern: Document Template Clone =====\n");

        // 创建一个标准报告模板
        System.out.println("--- Step 1: Create a template ---");
        DocumentTemplate template = new DocumentTemplate(
            "Standard Report",
            "Monthly Report",
            "This is a standard report template.",
            Arrays.asList("Introduction", "Body", "Conclusion"),
            new Author("Template Author", "General Dept")
        );
        System.out.println("Template: " + template);
        System.out.println("Template sections hash: " + System.identityHashCode(template.getSections()));
        System.out.println("Template author hash: " + System.identityHashCode(template.getAuthor()));
        System.out.println();

        // 使用浅克隆创建新文档（快速但不安全）
        System.out.println("--- Step 2: Shallow Clone (Quick but unsafe) ---");
        DocumentTemplate doc1 = template.clone();
        doc1.setTemplateName("Report A");
        doc1.setTitle("January Report");
        doc1.getAuthor().setName("Alice");
        doc1.getAuthor().setDepartment("Sales Dept");
        // 尝试修改sections
        doc1.getSections().add("Appendix");

        System.out.println("Doc1 (shallow clone): " + doc1);
        System.out.println("Doc1 sections hash: " + System.identityHashCode(doc1.getSections()));
        System.out.println();

        System.out.println("Template after shallow clone modified:");
        System.out.println("Template: " + template);
        System.out.println("注意：Template的author和sections也被修改了（共享引用）！");
        System.out.println("Same sections? " + (template.getSections() == doc1.getSections()));
        System.out.println("Same author? " + (template.getAuthor() == doc1.getAuthor()));
        System.out.println();

        // 使用深克隆创建新文档（安全且独立）
        System.out.println("--- Step 3: Deep Clone (Safe and Independent) ---");

        // 重新创建干净模板
        DocumentTemplate template2 = new DocumentTemplate(
            "Standard Report",
            "Monthly Report",
            "This is a standard report template.",
            Arrays.asList("Introduction", "Body", "Conclusion"),
            new Author("Template Author", "General Dept")
        );

        DocumentTemplate doc2 = template2.deepClone();
        doc2.setTemplateName("Report B");
        doc2.setTitle("February Report");
        doc2.getAuthor().setName("Bob");
        doc2.getAuthor().setDepartment("Tech Dept");
        doc2.getSections().add("References");

        System.out.println("Doc2 (deep clone): " + doc2);
        System.out.println("Doc2 sections hash: " + System.identityHashCode(doc2.getSections()));
        System.out.println();

        System.out.println("Template2 after deep clone modified:");
        System.out.println("Template2: " + template2);
        System.out.println("注意：Template2完全不受影响（独立对象）！");
        System.out.println("Same sections? " + (template2.getSections() == doc2.getSections()));
        System.out.println("Same author? " + (template2.getAuthor() == doc2.getAuthor()));
        System.out.println();

        // 批量克隆演示
        System.out.println("--- Step 4: Batch Clone from Template ---");
        String[] months = {"March", "April", "May"};
        String[] authors = {"Carol", "David", "Eve"};
        String[] depts = {"HR", "Finance", "Marketing"};

        for (int i = 0; i < months.length; i++) {
            DocumentTemplate report = template2.deepClone();
            report.setTemplateName(months[i] + " Report");
            report.setTitle(months[i] + " Monthly Report");
            report.getAuthor().setName(authors[i]);
            report.getAuthor().setDepartment(depts[i]);
            System.out.println("Created: " + report.getTemplateName() +
                " by " + report.getAuthor().getName() +
                " (" + report.getAuthor().getDepartment() + ")");
        }

        System.out.println("\n===== Demo Complete =====");
    }
}
