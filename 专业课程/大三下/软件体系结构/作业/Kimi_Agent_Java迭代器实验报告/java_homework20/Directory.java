import java.util.ArrayList;
import java.util.List;

public class Directory extends Entry {
    private List<Entry> entries = new ArrayList<>();

    public Directory(String name) {
        super(name, 0);
    }

    @Override
    public int getSize() {
        int total = 0;
        for (Entry e : entries) {
            total += e.getSize();
        }
        return total;
    }

    @Override
    public void add(Entry entry) throws FileTreatmentException {
        entries.add(entry);
    }

    public List<Entry> getEntries() {
        return entries;
    }

    @Override
    public void printList(String prefix) {
        System.out.println(prefix + "/" + getName() + " [dir, " + getSize() + " bytes]");
        String childPrefix = prefix + "  ";
        for (Entry e : entries) {
            e.printList(childPrefix);
        }
    }
}
