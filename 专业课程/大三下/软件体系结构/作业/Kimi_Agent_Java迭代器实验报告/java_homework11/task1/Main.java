/**
 * Main: 测试类
 * 1. 课堂Prototype例子（MessageBox + UnderlinePen）
 * 2. 浅克隆与深克隆的对比演示
 */
public class Main {
    public static void main(String[] args) {
        System.out.println("===== Prototype Pattern Demo =====\n");

        // ========== Part 1: 课堂例子 ==========
        System.out.println("--- [1] Prototype Pattern: String Output ---");
        Manager manager = new Manager();

        // 注册原型
        UnderlinePen upen = new UnderlinePen('~');
        MessageBox mbox = new MessageBox('*');
        MessageBox sbox = new MessageBox('/');

        manager.register("strong message", upen);
        manager.register("warning box", mbox);
        manager.register("slash box", sbox);

        // 通过克隆创建新产品
        Product p1 = manager.create("strong message");
        p1.use("Hello, World!");

        Product p2 = manager.create("warning box");
        p2.use("Warning!");

        Product p3 = manager.create("slash box");
        p3.use("Hello, World!");

        System.out.println();

        // ========== Part 2: 浅克隆 vs 深克隆 ==========
        System.out.println("--- [2] Shallow Clone vs Deep Clone ---");

        Address addr = new Address("Xiamen", "Software Park");
        Student original = new Student("Alice", 20, addr);

        System.out.println("Original: " + original);
        System.out.println("Original address hash: " + System.identityHashCode(original.getAddress()));
        System.out.println();

        // 浅克隆
        System.out.println("=== Shallow Clone ===");
        Student shallow = original.clone();
        System.out.println("Shallow:  " + shallow);
        System.out.println("Shallow address hash: " + System.identityHashCode(shallow.getAddress()));
        System.out.println("Same address object? " + (original.getAddress() == shallow.getAddress()));

        // 修改浅克隆对象的地址
        shallow.setName("Bob");
        shallow.getAddress().setCity("Beijing");
        System.out.println("\nAfter modifying shallow clone's address.city to 'Beijing':");
        System.out.println("Original: " + original);
        System.out.println("Shallow:  " + shallow);
        System.out.println("注意：修改shallow的address也影响了original的address（共享引用）！");

        System.out.println();

        // 重置
        Address addr2 = new Address("Xiamen", "Software Park");
        Student original2 = new Student("Alice", 20, addr2);

        // 深克隆
        System.out.println("=== Deep Clone ===");
        Student deep = original2.deepClone();
        System.out.println("Deep:     " + deep);
        System.out.println("Deep address hash: " + System.identityHashCode(deep.getAddress()));
        System.out.println("Same address object? " + (original2.getAddress() == deep.getAddress()));

        // 修改深克隆对象的地址
        deep.setName("Charlie");
        deep.getAddress().setCity("Shanghai");
        System.out.println("\nAfter modifying deep clone's address.city to 'Shanghai':");
        System.out.println("Original: " + original2);
        System.out.println("Deep:     " + deep);
        System.out.println("注意：修改deep的address不影响original的address（独立对象）！");

        System.out.println("\n===== Demo Complete =====");
    }
}
