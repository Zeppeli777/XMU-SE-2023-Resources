public interface Strategy {
    Hand nextHand();
    void study(boolean win);
    String getStrategyName();
}
