/**
 * MilkFlavor: 具体实现化 - 加奶
 */
public class MilkFlavor extends Flavor {
    @Override
    public String add() {
        return "Adding milk... Done!";
    }

    @Override
    public String getName() {
        return "Milk";
    }
}
