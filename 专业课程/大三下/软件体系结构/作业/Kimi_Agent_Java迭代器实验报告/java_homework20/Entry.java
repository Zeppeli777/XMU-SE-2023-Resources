public abstract class Entry {
    protected String name;
    protected int size;

    public Entry(String name, int size) {
        this.name = name;
        this.size = size;
    }

    public String getName() {
        return name;
    }

    public int getSize() {
        return size;
    }

    public abstract void printList(String prefix);

    public void add(Entry entry) throws FileTreatmentException {
        throw new FileTreatmentException("Cannot add to a file: " + getName());
    }

    @Override
    public String toString() {
        return getName() + " (" + getSize() + " bytes)";
    }
}
