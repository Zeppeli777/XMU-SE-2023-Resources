/**
 * Document: 环境类（Context）
 * 维护当前状态，并将操作委托给当前状态对象
 */
public class Document {
    private String title;
    private String content;
    private String author;
    private DocumentState state;

    // 所有状态对象
    private final DocumentState draftState;
    private final DocumentState pendingState;
    private final DocumentState approvedState;
    private final DocumentState rejectedState;
    private final DocumentState archivedState;

    public Document(String title, String content, String author) {
        this.title = title;
        this.content = content;
        this.author = author;

        this.draftState = new DraftState();
        this.pendingState = new PendingReviewState();
        this.approvedState = new ApprovedState();
        this.rejectedState = new RejectedState();
        this.archivedState = new ArchivedState();

        // 初始状态：草稿
        this.state = draftState;
    }

    // 状态切换方法
    public void setState(DocumentState state) {
        this.state = state;
        System.out.println("  [State changed to: " + state.getStateName() + "]");
    }

    public DocumentState getDraftState() { return draftState; }
    public DocumentState getPendingState() { return pendingState; }
    public DocumentState getApprovedState() { return approvedState; }
    public DocumentState getRejectedState() { return rejectedState; }
    public DocumentState getArchivedState() { return archivedState; }

    // 委托给当前状态
    public void submit() { state.submit(this); }
    public void approve() { state.approve(this); }
    public void reject() { state.reject(this); }
    public void withdraw() { state.withdraw(this); }
    public void archive() { state.archive(this); }

    public String getStateName() { return state.getStateName(); }
    public String getTitle() { return title; }
    public String getAuthor() { return author; }
}
