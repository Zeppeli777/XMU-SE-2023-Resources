import java.util.Observer;
import java.util.Observable;

/**
 * HexObserver: 十六进制观察者（新增）
 * 以十六进制形式输出观察到的随机数
 * 体现了Observer模式的扩展性：新增观察者无需修改被观察者
 */
public class HexObserver implements Observer {
    private String name;

    public HexObserver(String name) {
        this.name = name;
    }

    @Override
    public void update(Observable o, Object arg) {
        int number = (Integer) arg;
        System.out.println("  [" + name + "] Hex: 0x" + Integer.toHexString(number).toUpperCase());
    }
}
