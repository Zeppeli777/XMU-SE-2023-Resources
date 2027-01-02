/**
 * MediumCup: 扩充抽象化 - 中杯
 */
public class MediumCup extends Cup {

    public MediumCup(Flavor flavor) {
        super(flavor);
    }

    @Override
    public String getSize() {
        return "Medium";
    }
}
