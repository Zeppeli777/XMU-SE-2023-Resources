/**
 * Main: 测试类
 * 演示透明装饰模式和半透明装饰模式的区别
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Decorator Pattern Demo =====\n");

        // ========== 透明装饰模式 ==========
        System.out.println("--- [1] Transparent Decorator Mode ---");
        System.out.println("特点：所有对象通过同一接口(Cipher)访问，");
        System.out.println("      客户端完全不知道对象是否被装饰。\n");

        // 基础加密
        Cipher simple = new SimpleCipher();
        System.out.println("Simple encrypt: " + simple.encrypt("Hello"));
        System.out.println("Simple decrypt: " + simple.decrypt(simple.encrypt("Hello")));
        System.out.println();

        // 单层装饰：Reverse
        Cipher reverse = new ReverseCipher(new SimpleCipher());
        System.out.println("Reverse+Simple encrypt: " + reverse.encrypt("Hello"));
        System.out.println("Reverse+Simple decrypt: " + reverse.decrypt(reverse.encrypt("Hello")));
        System.out.println();

        // 多层装饰：Modulo + Reverse + Simple
        Cipher multi = new ModuloCipher(new ReverseCipher(new SimpleCipher()), 7);
        String encrypted = multi.encrypt("Hello");
        System.out.println("Modulo+Reverse+Simple encrypt: " + encrypted);
        System.out.println("Modulo+Reverse+Simple decrypt: " + multi.decrypt(encrypted));
        System.out.println();

        // 透明性演示：客户端只关心Cipher接口
        System.out.println("--- Transparency Test ---");
        useCipher(new SimpleCipher(), "World");
        useCipher(new ReverseCipher(new SimpleCipher()), "World");
        useCipher(new ModuloCipher(new SimpleCipher(), 5), "World");
        useCipher(new ModuloCipher(new ReverseCipher(new SimpleCipher()), 7), "World");

        System.out.println();

        // ========== 半透明装饰模式 ==========
        System.out.println("--- [2] Semi-transparent Decorator Mode ---");
        System.out.println("特点：装饰器添加了接口中没有的新方法，");
        System.out.println("      客户端需要知道具体装饰器类型才能使用。\n");

        // 作为Cipher使用（透明部分）
        LoggingCipher logging = new LoggingCipher(new SimpleCipher());
        System.out.println("Logging encrypt: " + logging.encrypt("Hello"));
        System.out.println("Logging encrypt: " + logging.encrypt("World"));

        // 半透明部分：调用额外方法（需要知道是LoggingCipher类型）
        System.out.println("\n--- Extra methods (semi-transparent) ---");
        System.out.println("Encrypt count: " + logging.getEncryptCount());
        System.out.println("Operation log:");
        System.out.println(logging.getLog());

        // 多层装饰 + 日志
        System.out.println("--- Multi-layer with logging (outermost) ---");
        LoggingCipher multiLog = new LoggingCipher(
            new ReverseCipher(new SimpleCipher())
        );
        System.out.println("Encrypt: " + multiLog.encrypt("Test"));
        System.out.println("Encrypt count: " + multiLog.getEncryptCount());
        System.out.println("Log:\n" + multiLog.getLog());

        System.out.println();

        // ========== 对比总结 ==========
        System.out.println("--- [3] Comparison Summary ---");
        System.out.println("Transparent:  cipher.encrypt() only");
        System.out.println("               -> Works for ALL Cipher objects");
        System.out.println("Semi-transparent: cipher.encrypt() + ((LoggingCipher)cipher).getLog()");
        System.out.println("               -> Need to know actual type for extra methods");

        System.out.println("\n===== Demo Complete =====");
    }

    /**
     * 透明装饰模式的体现：
     * 此方法接受任何Cipher对象，不关心它是否被装饰
     */
    static void useCipher(Cipher cipher, String text) {
        String enc = cipher.encrypt(text);
        String dec = cipher.decrypt(enc);
        System.out.println("Cipher " + cipher.getClass().getSimpleName()
            + ": \"" + text + "\" -> \"" + enc + "\" -> \"" + dec + "\"");
    }
}
