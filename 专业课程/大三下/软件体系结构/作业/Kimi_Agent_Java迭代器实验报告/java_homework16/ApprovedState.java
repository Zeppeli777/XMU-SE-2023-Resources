/**
 * ApprovedState: 已批准状态
 * 可以归档或驳回，不能提交/审批/撤回
 */
public class ApprovedState implements DocumentState {

    @Override
    public void submit(Document doc) {
        System.out.println("  ERROR: Approved document cannot be resubmitted.");
    }

    @Override
    public void approve(Document doc) {
        System.out.println("  ERROR: Document is already approved.");
    }

    @Override
    public void reject(Document doc) {
        System.out.println("  Approved document overturned and rejected.");
        doc.setState(doc.getRejectedState());
    }

    @Override
    public void withdraw(Document doc) {
        System.out.println("  ERROR: Approved document cannot be withdrawn.");
    }

    @Override
    public void archive(Document doc) {
        System.out.println("  Approved document archived.");
        doc.setState(doc.getArchivedState());
    }

    @Override
    public String getStateName() {
        return "Approved";
    }
}
