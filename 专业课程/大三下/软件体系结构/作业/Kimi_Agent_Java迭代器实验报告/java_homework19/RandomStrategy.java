import java.util.Random;

public class RandomStrategy implements Strategy {
    private Random random;

    public RandomStrategy() {
        random = new Random();
    }

    @Override
    public Hand nextHand() {
        return Hand.getHand(random.nextInt(3));
    }

    @Override
    public void study(boolean win) {
        // Random strategy doesn't learn
    }

    @Override
    public String getStrategyName() {
        return "Random Strategy";
    }
}
