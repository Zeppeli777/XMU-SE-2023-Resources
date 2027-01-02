import javax.swing.*;

public class Main {
    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception e) {
            e.printStackTrace();
        }

        SwingUtilities.invokeLater(() -> new FileBrowserFrame());

        System.out.println("==============================================");
        System.out.println("  Composite Pattern - File Browser");
        System.out.println("==============================================");
        System.out.println();
        System.out.println("GUI window opened!");
        System.out.println("Features:");
        System.out.println("  - Browse real directory from your computer");
        System.out.println("  - View tree structure using JTree");
        System.out.println("  - Composite pattern: Entry + FileEntry + Directory");
        System.out.println("  - Show composite print output");
        System.out.println();

        consoleDemo();
    }

    private static void consoleDemo() {
        System.out.println("Console Demo - Composite Structure:");
        System.out.println("-".repeat(50));

        try {
            Directory root = new Directory("root");
            Directory bin = new Directory("bin");
            Directory tmp = new Directory("tmp");
            Directory usr = new Directory("usr");

            root.add(bin);
            root.add(tmp);
            root.add(usr);

            bin.add(new FileEntry("vi", 10000));
            bin.add(new FileEntry("latex", 20000));

            Directory yuki = new Directory("yuki");
            usr.add(yuki);
            yuki.add(new FileEntry("composite.java", 3500));
            yuki.add(new FileEntry("memo.txt", 1200));

            root.printList("");

            System.out.println("-".repeat(50));
            System.out.println("Total size: " + root.getSize() + " bytes");
            System.out.println("Design: Component(Entry) + Leaf(FileEntry) + Composite(Directory)");

        } catch (FileTreatmentException e) {
            e.printStackTrace();
        }
    }
}
