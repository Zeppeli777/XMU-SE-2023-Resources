import java.util.Observer;
import java.util.Observable;

/**
 * GraphObserver: 图形观察者
 * 以图形（星号条形图）形式输出观察到的随机数
 */
public class GraphObserver implements Observer {
    private String name;

    public GraphObserver(String name) {
        this.name = name;
    }

    @Override
    public void update(Observable o, Object arg) {
        int number = (Integer) arg;
        StringBuilder graph = new StringBuilder("  [" + name + "] Graph: ");
        for (int i = 0; i < number; i++) {
            graph.append("*");
        }
        System.out.println(graph + " (" + number + ")");
    }
}
