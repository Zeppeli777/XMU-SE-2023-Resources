/**
 * LargeCup: 扩充抽象化 - 大杯
 */
public class LargeCup extends Cup {

    public LargeCup(Flavor flavor) {
        super(flavor);
    }

    @Override
    public String getSize() {
        return "Large";
    }
}
