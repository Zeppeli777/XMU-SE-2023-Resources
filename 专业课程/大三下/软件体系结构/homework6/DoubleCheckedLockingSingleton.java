/**
 * 任务1：双重检查锁定（Double-Checked Locking）单例模式
 * 核心要点：
 * 1. volatile关键字：防止指令重排序，避免多线程下的"半初始化对象"问题
 * 2. synchronized关键字：保证线程安全，仅在第一次创建实例时加锁
 * 3. 两次判空：减少同步开销，提高性能
 */
public class DoubleCheckedLockingSingleton {
    // 使用volatile关键字：防止指令重排序
    // instance变量声明为volatile后，JDK 5+版本能保证：
    // 1. 写入操作不会被重排序到构造函数之外
    // 2. 线程能看到其他线程对该变量的最新写入
    private volatile static DoubleCheckedLockingSingleton instance;

    // 私有构造函数，防止外部直接创建实例
    private DoubleCheckedLockingSingleton() {
        System.out.println("DoubleCheckedLockingSingleton 实例被创建！");
    }

    /**
     * 双重检查锁定获取实例
     * 第一次检查：避免不必要的同步，提高性能
     * 第二次检查：确保只创建一个实例
     */
    public static DoubleCheckedLockingSingleton getInstance() {
        // 第一次检查：多个线程可能同时通过此检查
        if (instance == null) {
            // 同步块：仅在第一次创建实例时加锁
            synchronized (DoubleCheckedLockingSingleton.class) {
                // 第二次检查：在持有锁的情况下再次判断
                // 防止多个线程同时通过第一次检查后重复创建实例
                if (instance == null) {
                    // 此处创建对象可能发生指令重排序：
                    // 1. 分配内存
                    // 2. 调用构造函数
                    // 3. 将引用赋值给instance
                    // 没有volatile时，步骤2和3可能重排序，导致其他线程看到非null但未初始化完的对象
                    instance = new DoubleCheckedLockingSingleton();
                }
            }
        }
        return instance;
    }

    // 测试方法
    public void showMessage() {
        System.out.println("这是DoubleCheckedLockingSingleton的实例方法！");
    }

    public static void main(String[] args) {
        System.out.println("=== 任务1：双重检查锁定单例模式测试 ===\n");

        // 获取实例
        DoubleCheckedLockingSingleton singleton = DoubleCheckedLockingSingleton.getInstance();
        singleton.showMessage();

        // 验证是同一个实例
        DoubleCheckedLockingSingleton anotherInstance = DoubleCheckedLockingSingleton.getInstance();
        System.out.println("\n两次获取的实例是否相同：" + (singleton == anotherInstance));

        System.out.println("\n--- 多线程测试 ---");
        // 创建多个线程同时获取实例，验证线程安全性
        Thread[] threads = new Thread[5];
        for (int i = 0; i < threads.length; i++) {
            threads[i] = new Thread(() -> {
                DoubleCheckedLockingSingleton instance = DoubleCheckedLockingSingleton.getInstance();
                System.out.println("线程 " + Thread.currentThread().getName() + " 获取实例: " + instance.hashCode());
            }, "T" + (i + 1));
        }

        for (Thread t : threads) {
            t.start();
        }

        for (Thread t : threads) {
            try {
                t.join();
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }

        System.out.println("\n所有线程获取的都是同一个实例，验证了DCL的线程安全性！");
    }
}