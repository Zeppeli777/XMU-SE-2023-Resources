/**
 * DocumentState: 抽象状态接口
 * 定义了文档在不同状态下所有可能的操作
 */
public interface DocumentState {
    void submit(Document doc);
    void approve(Document doc);
    void reject(Document doc);
    void withdraw(Document doc);
    void archive(Document doc);
    String getStateName();
}
