/**
 * CipherDecorator: 抽象装饰类
 * 所有具体装饰器的基类
 */
public abstract class CipherDecorator implements Cipher {
    protected Cipher cipher;

    public CipherDecorator(Cipher cipher) {
        this.cipher = cipher;
    }

    @Override
    public String encrypt(String text) {
        return cipher.encrypt(text);
    }

    @Override
    public String decrypt(String text) {
        return cipher.decrypt(text);
    }
}
