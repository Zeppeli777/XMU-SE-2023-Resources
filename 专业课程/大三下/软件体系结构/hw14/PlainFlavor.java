/**
 * PlainFlavor: 具体实现化 - 什么都不加（原味）
 */
public class PlainFlavor extends Flavor {
    @Override
    public String add() {
        return "No addition. Keeping original taste.";
    }

    @Override
    public String getName() {
        return "Plain (nothing added)";
    }
}
