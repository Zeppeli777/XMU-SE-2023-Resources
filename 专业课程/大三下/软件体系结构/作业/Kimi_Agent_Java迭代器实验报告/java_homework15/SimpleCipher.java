/**
 * SimpleCipher: 具体构件 - 简单移位加密
 * 最简单的加密算法：字母移位3位
 */
public class SimpleCipher implements Cipher {

    @Override
    public String encrypt(String text) {
        StringBuilder sb = new StringBuilder();
        for (char c : text.toCharArray()) {
            if (Character.isLetter(c)) {
                char base = Character.isUpperCase(c) ? 'A' : 'a';
                sb.append((char) ((c - base + 3) % 26 + base));
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }

    @Override
    public String decrypt(String text) {
        StringBuilder sb = new StringBuilder();
        for (char c : text.toCharArray()) {
            if (Character.isLetter(c)) {
                char base = Character.isUpperCase(c) ? 'A' : 'a';
                sb.append((char) ((c - base - 3 + 26) % 26 + base));
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }
}
