/**
 * TCLTVFactory: 具体工厂 - TCL电视机工厂
 */
public class TCLTVFactory extends TVFactory {

    @Override
    public Television createTV() {
        System.out.println("=== TCL电视机工厂正在生产... ===");
        return new TCLTV();
    }
}
