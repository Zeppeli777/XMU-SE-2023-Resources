public class Player {
    private String name;
    private Strategy strategy;
    private int winCount = 0;
    private int loseCount = 0;
    private int gameCount = 0;

    public Player(String name, Strategy strategy) {
        this.name = name;
        this.strategy = strategy;
    }

    public Hand nextHand() {
        return strategy.nextHand();
    }

    public void win() {
        strategy.study(true);
        winCount++;
        gameCount++;
    }

    public void lose() {
        strategy.study(false);
        loseCount++;
        gameCount++;
    }

    public void even() {
        gameCount++;
    }

    public String getName() {
        return name;
    }

    public Strategy getStrategy() {
        return strategy;
    }

    public int getWinCount() {
        return winCount;
    }

    public int getLoseCount() {
        return loseCount;
    }

    public int getGameCount() {
        return gameCount;
    }

    @Override
    public String toString() {
        return name + " [" + strategy.getStrategyName() + "] - "
                + winCount + "W / " + loseCount + "L / "
                + (gameCount - winCount - loseCount) + "D";
    }
}
