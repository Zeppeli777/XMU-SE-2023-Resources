import javax.swing.*;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;

public class GameFrame extends JFrame implements ActionListener {
    private Player player1;
    private Player player2;

    private JLabel titleLabel;
    private JLabel player1Label;
    private JLabel player2Label;
    private JLabel vsLabel;
    private JLabel resultLabel;
    private JLabel scoreLabel;
    private JLabel historyLabel;

    private JButton rockButton;
    private JButton scissorsButton;
    private JButton paperButton;
    private JButton autoButton;
    private JButton resetButton;

    private JTextArea historyArea;
    private JComboBox<String> strategyCombo1;
    private JComboBox<String> strategyCombo2;

    private int round = 0;

    public GameFrame() {
        setTitle("Rock Paper Scissors - Strategy Pattern GUI");
        setSize(700, 600);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        // Main panel
        JPanel mainPanel = new JPanel(new BorderLayout(10, 10));
        mainPanel.setBorder(BorderFactory.createEmptyBorder(15, 15, 15, 15));
        mainPanel.setBackground(new Color(240, 248, 255));

        // Title
        titleLabel = new JLabel("\u270A  Rock Paper Scissors - Strategy Pattern  \u270B", JLabel.CENTER);
        titleLabel.setFont(new Font("Microsoft YaHei", Font.BOLD, 22));
        titleLabel.setForeground(new Color(25, 55, 95));
        mainPanel.add(titleLabel, BorderLayout.NORTH);

        // Center panel - Game display
        JPanel centerPanel = new JPanel(new GridLayout(3, 1, 5, 5));
        centerPanel.setBackground(new Color(240, 248, 255));

        JPanel playersPanel = new JPanel(new FlowLayout(FlowLayout.CENTER, 30, 10));
        playersPanel.setBackground(new Color(240, 248, 255));

        player1Label = new JLabel("Player 1: ?", JLabel.CENTER);
        player1Label.setFont(new Font("Microsoft YaHei", Font.BOLD, 18));
        player1Label.setForeground(new Color(30, 100, 180));

        vsLabel = new JLabel("VS", JLabel.CENTER);
        vsLabel.setFont(new Font("Microsoft YaHei", Font.BOLD, 24));
        vsLabel.setForeground(new Color(180, 50, 50));

        player2Label = new JLabel("Player 2: ?", JLabel.CENTER);
        player2Label.setFont(new Font("Microsoft YaHei", Font.BOLD, 18));
        player2Label.setForeground(new Color(180, 80, 30));

        playersPanel.add(player1Label);
        playersPanel.add(vsLabel);
        playersPanel.add(player2Label);

        resultLabel = new JLabel("Choose your hand!", JLabel.CENTER);
        resultLabel.setFont(new Font("Microsoft YaHei", Font.BOLD, 20));
        resultLabel.setForeground(new Color(50, 120, 50));

        scoreLabel = new JLabel("Score: 0W / 0L / 0D", JLabel.CENTER);
        scoreLabel.setFont(new Font("Microsoft YaHei", Font.PLAIN, 16));
        scoreLabel.setForeground(new Color(80, 80, 80));

        centerPanel.add(playersPanel);
        centerPanel.add(resultLabel);
        centerPanel.add(scoreLabel);

        mainPanel.add(centerPanel, BorderLayout.CENTER);

        // East panel - Strategy selection and History
        JPanel eastPanel = new JPanel(new BorderLayout(5, 5));
        eastPanel.setBackground(new Color(240, 248, 255));
        eastPanel.setPreferredSize(new Dimension(250, 0));

        JPanel strategyPanel = new JPanel(new GridLayout(4, 1, 5, 5));
        strategyPanel.setBackground(new Color(240, 248, 255));
        strategyPanel.setBorder(BorderFactory.createTitledBorder("Strategy Settings"));

        String[] strategies = { "Random", "Winning (Stick if win)", "Probability (Adaptive)" };

        strategyCombo1 = new JComboBox<>(strategies);
        strategyCombo2 = new JComboBox<>(strategies);
        strategyCombo2.setSelectedIndex(2); // Default player2 to ProbStrategy

        strategyPanel.add(new JLabel("Player 1 Strategy:"));
        strategyPanel.add(strategyCombo1);
        strategyPanel.add(new JLabel("Player 2 Strategy:"));
        strategyPanel.add(strategyCombo2);

        historyArea = new JTextArea(12, 20);
        historyArea.setFont(new Font("Consolas", Font.PLAIN, 12));
        historyArea.setEditable(false);
        JScrollPane scrollPane = new JScrollPane(historyArea);
        scrollPane.setBorder(BorderFactory.createTitledBorder("Game History"));

        eastPanel.add(strategyPanel, BorderLayout.NORTH);
        eastPanel.add(scrollPane, BorderLayout.CENTER);

        mainPanel.add(eastPanel, BorderLayout.EAST);

        // South panel - Buttons
        JPanel buttonPanel = new JPanel(new FlowLayout(FlowLayout.CENTER, 15, 10));
        buttonPanel.setBackground(new Color(220, 235, 250));
        buttonPanel.setBorder(BorderFactory.createEmptyBorder(5, 5, 5, 5));

        rockButton = createButton("\u270A Rock", new Color(180, 60, 60));
        scissorsButton = createButton("\u270C Scissors", new Color(60, 120, 180));
        paperButton = createButton("\u270B Paper", new Color(60, 150, 80));
        autoButton = createButton("Auto Play 10 Rounds", new Color(120, 80, 160));
        resetButton = createButton("Reset Game", new Color(100, 100, 100));

        buttonPanel.add(rockButton);
        buttonPanel.add(scissorsButton);
        buttonPanel.add(paperButton);
        buttonPanel.add(new JLabel(" | "));
        buttonPanel.add(autoButton);
        buttonPanel.add(resetButton);

        mainPanel.add(buttonPanel, BorderLayout.SOUTH);

        add(mainPanel);

        // Initialize players
        initPlayers();

        setVisible(true);
    }

    private JButton createButton(String text, Color color) {
        JButton btn = new JButton(text);
        btn.setFont(new Font("Microsoft YaHei", Font.BOLD, 14));
        btn.setBackground(color);
        btn.setForeground(Color.WHITE);
        btn.setFocusPainted(false);
        btn.addActionListener(this);
        return btn;
    }

    private void initPlayers() {
        Strategy s1 = createStrategy(strategyCombo1.getSelectedIndex());
        Strategy s2 = createStrategy(strategyCombo2.getSelectedIndex());
        player1 = new Player("You", s1);
        player2 = new Player("Computer", s2);
        updateScore();
    }

    private Strategy createStrategy(int index) {
        switch (index) {
            case 0: return new RandomStrategy();
            case 1: return new WinningStrategy();
            case 2: return new ProbStrategy();
            default: return new RandomStrategy();
        }
    }

    @Override
    public void actionPerformed(ActionEvent e) {
        Object source = e.getSource();

        if (source == resetButton) {
            round = 0;
            historyArea.setText("");
            initPlayers();
            resultLabel.setText("Game reset! Choose your hand!");
            player1Label.setText("Player 1: ?");
            player2Label.setText("Player 2: ?");
            return;
        }

        if (source == autoButton) {
            autoPlay(10);
            return;
        }

        int handValue;
        if (source == rockButton) handValue = Hand.ROCK;
        else if (source == scissorsButton) handValue = Hand.SCISSORS;
        else if (source == paperButton) handValue = Hand.PAPER;
        else return;

        // Set player1's strategy based on button click (manual play)
        Hand hand1 = Hand.getHand(handValue);
        Hand hand2 = player2.nextHand();

        playRound(hand1, hand2);
    }

    private void playRound(Hand hand1, Hand hand2) {
        round++;

        player1Label.setText("You: " + hand1.toString());
        player2Label.setText("CPU: " + hand2.toString());

        String result;
        if (hand1.isStrongerThan(hand2)) {
            player1.win();
            player2.lose();
            result = "\u2705 You WIN!";
        } else if (hand1.isWeakerThan(hand2)) {
            player1.lose();
            player2.win();
            result = "\u274C You LOSE!";
        } else {
            player1.even();
            player2.even();
            result = "\u25AA DRAW!";
        }

        resultLabel.setText("Round " + round + ": " + result);
        updateScore();

        String log = String.format("R%2d | You:%-12s CPU:%-12s -> %s\n",
                round, hand1.getName(), hand2.getName(),
                result.contains("WIN") ? "Win" : result.contains("LOSE") ? "Lose" : "Draw");
        historyArea.insert(log, 0);
    }

    private void autoPlay(int rounds) {
        for (int i = 0; i < rounds; i++) {
            Hand hand1 = player1.nextHand();
            Hand hand2 = player2.nextHand();
            playRound(hand1, hand2);
        }
    }

    private void updateScore() {
        scoreLabel.setText(String.format("Score: %dW / %dL / %dD  (Total: %d rounds)",
                player1.getWinCount(), player1.getLoseCount(),
                player1.getGameCount() - player1.getWinCount() - player1.getLoseCount(),
                player1.getGameCount()));
    }
}
