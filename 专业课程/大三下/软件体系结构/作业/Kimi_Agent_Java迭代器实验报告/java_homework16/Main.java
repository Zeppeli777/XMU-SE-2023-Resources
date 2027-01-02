/**
 * Main: 测试类
 * 演示 State 模式：文档审批工作流
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== State Pattern: Document Workflow =====\n");

        // 正常审批流程
        System.out.println("--- [1] Normal approval flow ---");
        Document doc1 = new Document("Budget 2026", "Annual budget proposal", "Alice");
        System.out.println("Document: " + doc1.getTitle() + " (Author: " + doc1.getAuthor() + ")");
        System.out.println("Current state: " + doc1.getStateName());

        doc1.submit();      // Draft -> Pending Review
        doc1.approve();     // Pending Review -> Approved
        doc1.archive();     // Approved -> Archived
        System.out.println("Final state: " + doc1.getStateName());

        System.out.println();

        // 驳回后重新提交
        System.out.println("--- [2] Reject and resubmit flow ---");
        Document doc2 = new Document("Project Plan", "Development roadmap", "Bob");
        System.out.println("Document: " + doc2.getTitle());
        System.out.println("Current state: " + doc2.getStateName());

        doc2.submit();      // Draft -> Pending Review
        doc2.reject();      // Pending Review -> Rejected
        doc2.submit();      // Rejected -> Pending Review (revised)
        doc2.approve();     // Pending Review -> Approved
        doc2.archive();     // Approved -> Archived
        System.out.println("Final state: " + doc2.getStateName());

        System.out.println();

        // 撤回流程
        System.out.println("--- [3] Withdraw flow ---");
        Document doc3 = new Document("Contract", "Vendor agreement", "Charlie");
        System.out.println("Document: " + doc3.getTitle());
        System.out.println("Current state: " + doc3.getStateName());

        doc3.submit();      // Draft -> Pending Review
        doc3.withdraw();    // Pending Review -> Draft
        doc3.submit();      // Draft -> Pending Review
        doc3.approve();     // Pending Review -> Approved
        doc3.archive();     // Approved -> Archived
        System.out.println("Final state: " + doc3.getStateName());

        System.out.println();

        // 错误操作演示
        System.out.println("--- [4] Invalid operations ---");
        Document doc4 = new Document("Report", "Monthly report", "David");
        System.out.println("Document: " + doc4.getTitle());
        System.out.println("Current state: " + doc4.getStateName());

        doc4.approve();     // Error: cannot approve draft
        doc4.reject();      // Error: cannot reject draft
        doc4.submit();      // Draft -> Pending Review
        doc4.submit();      // Error: already pending
        doc4.approve();     // Pending Review -> Approved
        doc4.approve();     // Error: already approved
        doc4.archive();     // Approved -> Archived
        doc4.submit();      // Error: already archived
        System.out.println("Final state: " + doc4.getStateName());

        System.out.println("\n===== Demo Complete =====");
    }
}
