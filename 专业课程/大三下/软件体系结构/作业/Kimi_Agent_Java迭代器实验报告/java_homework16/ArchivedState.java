/**
 * ArchivedState: 已归档状态
 * 终态，任何操作都提示已归档
 */
public class ArchivedState implements DocumentState {

    @Override
    public void submit(Document doc) {
        System.out.println("  ERROR: Archived document cannot be submitted.");
    }

    @Override
    public void approve(Document doc) {
        System.out.println("  ERROR: Archived document cannot be approved.");
    }

    @Override
    public void reject(Document doc) {
        System.out.println("  ERROR: Archived document cannot be rejected.");
    }

    @Override
    public void withdraw(Document doc) {
        System.out.println("  ERROR: Archived document cannot be withdrawn.");
    }

    @Override
    public void archive(Document doc) {
        System.out.println("  ERROR: Document is already archived.");
    }

    @Override
    public String getStateName() {
        return "Archived";
    }
}
