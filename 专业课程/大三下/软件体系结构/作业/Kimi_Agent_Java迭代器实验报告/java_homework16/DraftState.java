/**
 * DraftState: 草稿状态
 * 可以提交或归档，但不能审批/驳回/撤回
 */
public class DraftState implements DocumentState {

    @Override
    public void submit(Document doc) {
        System.out.println("  Document submitted for review.");
        doc.setState(doc.getPendingState());
    }

    @Override
    public void approve(Document doc) {
        System.out.println("  ERROR: Cannot approve a draft document. Submit first.");
    }

    @Override
    public void reject(Document doc) {
        System.out.println("  ERROR: Cannot reject a draft document. Submit first.");
    }

    @Override
    public void withdraw(Document doc) {
        System.out.println("  ERROR: Draft document cannot be withdrawn.");
    }

    @Override
    public void archive(Document doc) {
        System.out.println("  Archiving draft document without review.");
        doc.setState(doc.getArchivedState());
    }

    @Override
    public String getStateName() {
        return "Draft";
    }
}
