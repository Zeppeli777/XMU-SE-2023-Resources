import javax.swing.SwingUtilities;
import javax.swing.UIManager;

public class Main {
    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception e) {
            e.printStackTrace();
        }

        SwingUtilities.invokeLater(() -> new GameFrame());

        // Console demo
        System.out.println("==============================================");
        System.out.println("  Rock Paper Scissors - Strategy Pattern");
        System.out.println("==============================================");
        System.out.println();
        System.out.println("GUI window opened!");
        System.out.println("You can also play in console mode:");
        System.out.println();

        // Quick console demo
        consoleDemo();
    }

    private static void consoleDemo() {
        Player p1 = new Player("RandomPlayer", new RandomStrategy());
        Player p2 = new Player("ProbPlayer", new ProbStrategy());

        System.out.println("Console Demo - 5 Rounds:");
        System.out.println("-".repeat(45));

        for (int i = 1; i <= 5; i++) {
            Hand h1 = p1.nextHand();
            Hand h2 = p2.nextHand();

            String result;
            if (h1.isStrongerThan(h2)) {
                p1.win(); p2.lose();
                result = "P1 Win";
            } else if (h1.isWeakerThan(h2)) {
                p1.lose(); p2.win();
                result = "P2 Win";
            } else {
                p1.even(); p2.even();
                result = "Draw";
            }
            System.out.printf("Round %d | %s vs %s -> %s%n", i, h1, h2, result);
        }

        System.out.println("-".repeat(45));
        System.out.println(p1);
        System.out.println(p2);
    }
}
