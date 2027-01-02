/**
 * Cipher: 抽象构件接口
 * 所有加密器和装饰器都实现此接口
 */
public interface Cipher {
    String encrypt(String text);
    String decrypt(String text);
}
