import java.util.Observer;
import java.util.Observable;

/**
 * DigitObserver: 数字观察者
 * 以数字形式输出观察到的随机数
 */
public class DigitObserver implements Observer {
    private String name;

    public DigitObserver(String name) {
        this.name = name;
    }

    @Override
    public void update(Observable o, Object arg) {
        int number = (Integer) arg;
        System.out.println("  [" + name + "] Digit: " + number);
    }
}
