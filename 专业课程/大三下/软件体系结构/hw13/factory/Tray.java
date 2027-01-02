package factory;

import java.util.ArrayList;
import java.util.List;

/**
 * Tray: 抽象零件 - 托盘（包含多个Item）
 */
public abstract class Tray extends Item {
    protected List<Item> tray = new ArrayList<>();

    public Tray(String caption) {
        super(caption);
    }

    public void add(Item item) {
        tray.add(item);
    }
}
