/**
 * ModuloCipher: 透明装饰器 - 求模加密
 * 对每个字符的ASCII码进行求模运算，属于透明装饰（不添加新方法）
 */
public class ModuloCipher extends CipherDecorator {
    private int key;

    public ModuloCipher(Cipher cipher, int key) {
        super(cipher);
        this.key = key;
    }

    @Override
    public String encrypt(String text) {
        String result = super.encrypt(text);
        StringBuilder sb = new StringBuilder();
        for (char c : result.toCharArray()) {
            sb.append((char) ((c + key) % 128));
        }
        return sb.toString();
    }

    @Override
    public String decrypt(String text) {
        StringBuilder sb = new StringBuilder();
        for (char c : text.toCharArray()) {
            sb.append((char) ((c - key + 128) % 128));
        }
        return super.decrypt(sb.toString());
    }
}
