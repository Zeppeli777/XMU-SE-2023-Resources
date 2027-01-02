/**
 * HisenseTVFactory: 具体工厂 - 海信电视机工厂
 */
public class HisenseTVFactory extends TVFactory {

    @Override
    public Television createTV() {
        System.out.println("=== 海信电视机工厂正在生产... ===");
        return new HisenseTV();
    }
}
