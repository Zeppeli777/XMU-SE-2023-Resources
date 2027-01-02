/**
 * HaierTVFactory: 具体工厂 - 海尔电视机工厂
 */
public class HaierTVFactory extends TVFactory {

    @Override
    public Television createTV() {
        System.out.println("=== 海尔电视机工厂正在生产... ===");
        return new HaierTV();
    }
}
