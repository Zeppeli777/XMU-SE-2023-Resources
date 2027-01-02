/**
 * PendingReviewState: 待审批状态
 * 可以审批通过、驳回或撤回，但不能直接提交/归档
 */
public class PendingReviewState implements DocumentState {

    @Override
    public void submit(Document doc) {
        System.out.println("  ERROR: Document is already pending review.");
    }

    @Override
    public void approve(Document doc) {
        System.out.println("  Document approved by reviewer.");
        doc.setState(doc.getApprovedState());
    }

    @Override
    public void reject(Document doc) {
        System.out.println("  Document rejected by reviewer.");
        doc.setState(doc.getRejectedState());
    }

    @Override
    public void withdraw(Document doc) {
        System.out.println("  Document withdrawn by author.");
        doc.setState(doc.getDraftState());
    }

    @Override
    public void archive(Document doc) {
        System.out.println("  ERROR: Cannot archive a pending document. Approve or reject first.");
    }

    @Override
    public String getStateName() {
        return "Pending Review";
    }
}
