/**
 * LoggingCipher: 半透明装饰器 - 带日志记录的加密
 * 除了实现Cipher接口的encrypt/decrypt外，还添加了额外方法：
 * - getLog(): 获取加密操作日志
 * - getEncryptCount(): 获取加密次数
 * 客户端需要知道是LoggingCipher类型才能调用这些方法
 */
public class LoggingCipher extends CipherDecorator {
    private StringBuilder log;
    private int encryptCount;

    public LoggingCipher(Cipher cipher) {
        super(cipher);
        this.log = new StringBuilder();
        this.encryptCount = 0;
    }

    @Override
    public String encrypt(String text) {
        encryptCount++;
        log.append("[Encrypt #").append(encryptCount)
           .append("] Input: ").append(text).append("\n");

        String result = super.encrypt(text);

        log.append("[Encrypt #").append(encryptCount)
           .append("] Output: ").append(result).append("\n");

        return result;
    }

    @Override
    public String decrypt(String text) {
        log.append("[Decrypt] Input: ").append(text).append("\n");

        String result = super.decrypt(text);

        log.append("[Decrypt] Output: ").append(result).append("\n");

        return result;
    }

    // ========== 半透明：额外方法（不在Cipher接口中） ==========

    /**
     * 获取操作日志 - 半透明特性
     */
    public String getLog() {
        return log.toString();
    }

    /**
     * 获取加密次数 - 半透明特性
     */
    public int getEncryptCount() {
        return encryptCount;
    }

    /**
     * 清空日志 - 半透明特性
     */
    public void clearLog() {
        log.setLength(0);
        encryptCount = 0;
    }
}
