/**
 * SmallCup: 扩充抽象化 - 小杯
 */
public class SmallCup extends Cup {

    public SmallCup(Flavor flavor) {
        super(flavor);
    }

    @Override
    public String getSize() {
        return "Small";
    }
}
