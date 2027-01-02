import java.util.Observer;
import java.util.Observable;

/**
 * BinaryObserver: 二进制观察者（新增）
 * 以二进制形式输出观察到的随机数
 */
public class BinaryObserver implements Observer {
    private String name;

    public BinaryObserver(String name) {
        this.name = name;
    }

    @Override
    public void update(Observable o, Object arg) {
        int number = (Integer) arg;
        System.out.println("  [" + name + "] Binary: " + Integer.toBinaryString(number));
    }
}
