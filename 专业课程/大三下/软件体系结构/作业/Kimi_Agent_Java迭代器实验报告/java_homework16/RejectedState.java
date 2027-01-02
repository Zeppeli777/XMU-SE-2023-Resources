/**
 * RejectedState: 已驳回状态
 * 可以编辑后重新提交（回到草稿），可以归档
 */
public class RejectedState implements DocumentState {

    @Override
    public void submit(Document doc) {
        System.out.println("  Rejected document revised and resubmitted.");
        doc.setState(doc.getPendingState());
    }

    @Override
    public void approve(Document doc) {
        System.out.println("  ERROR: Rejected document must be revised before approval.");
    }

    @Override
    public void reject(Document doc) {
        System.out.println("  ERROR: Document is already rejected.");
    }

    @Override
    public void withdraw(Document doc) {
        System.out.println("  Rejected document withdrawn for revision.");
        doc.setState(doc.getDraftState());
    }

    @Override
    public void archive(Document doc) {
        System.out.println("  Rejected document archived.");
        doc.setState(doc.getArchivedState());
    }

    @Override
    public String getStateName() {
        return "Rejected";
    }
}
