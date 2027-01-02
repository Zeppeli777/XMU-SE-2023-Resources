/**
 * ReverseCipher: 透明装饰器 - 逆向输出加密
 * 将字符串反转，属于透明装饰（不添加新方法）
 */
public class ReverseCipher extends CipherDecorator {

    public ReverseCipher(Cipher cipher) {
        super(cipher);
    }

    @Override
    public String encrypt(String text) {
        // 先调用被装饰对象的加密，再反转结果
        String result = super.encrypt(text);
        return new StringBuilder(result).reverse().toString();
    }

    @Override
    public String decrypt(String text) {
        // 先反转，再调用被装饰对象的解密
        String reversed = new StringBuilder(text).reverse().toString();
        return super.decrypt(reversed);
    }
}
