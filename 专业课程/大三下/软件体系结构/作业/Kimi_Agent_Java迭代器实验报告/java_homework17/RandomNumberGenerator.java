import java.util.Observable;
import java.util.Random;

/**
 * RandomNumberGenerator: 被观察者（Subject）
 * 继承 JDK 的 Observable 类，生成随机数并通知所有观察者
 */
public class RandomNumberGenerator extends Observable {
    private Random random = new Random();
    private int number;

    /**
     * 生成指定次数的随机数，每次生成后通知观察者
     */
    public void generate(int count) {
        for (int i = 0; i < count; i++) {
            number = random.nextInt(50);  // 生成 0-49 的随机数
            System.out.println("\n[Generate] Number: " + number);
            
            // 标记状态已改变（必须调用，否则notifyObservers不生效）
            setChanged();
            
            // 通知所有观察者，传递生成的数字
            notifyObservers(number);
            
            try {
                Thread.sleep(100);  // 稍作延迟便于观察输出
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }

    public int getNumber() {
        return number;
    }
}
