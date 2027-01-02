/**
 * SugarFlavor: 具体实现化 - 加糖
 */
public class SugarFlavor extends Flavor {
    @Override
    public String add() {
        return "Adding sugar... Done!";
    }

    @Override
    public String getName() {
        return "Sugar";
    }
}
