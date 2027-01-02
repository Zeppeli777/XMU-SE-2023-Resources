public class Hand {
    public static final int ROCK = 0;
    public static final int SCISSORS = 1;
    public static final int PAPER = 2;

    private static final String[] NAME = { "Rock", "Scissors", "Paper" };
    private static final String[] EMOJI = { "\u270A", "\u270C", "\u270B" };

    private int handValue;

    private Hand(int handValue) {
        this.handValue = handValue;
    }

    private static final Hand[] hands = {
        new Hand(ROCK),
        new Hand(SCISSORS),
        new Hand(PAPER)
    };

    public static Hand getHand(int handValue) {
        return hands[handValue % 3];
    }

    public boolean isStrongerThan(Hand h) {
        return fight(h) == 1;
    }

    public boolean isWeakerThan(Hand h) {
        return fight(h) == -1;
    }

    private int fight(Hand h) {
        if (this == h) return 0;
        if ((this.handValue + 1) % 3 == h.handValue) return 1;
        return -1;
    }

    public String getName() {
        return NAME[handValue];
    }

    public String getEmoji() {
        return EMOJI[handValue];
    }

    public int getValue() {
        return handValue;
    }

    @Override
    public String toString() {
        return NAME[handValue] + " " + EMOJI[handValue];
    }
}
