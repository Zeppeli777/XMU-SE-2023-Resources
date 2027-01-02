import numpy as np
import matplotlib.pyplot as plt

def objective_function(x):
    """目标函数 f(x) = x^3 - 60x^2 - 4x + 6"""
    return x**3 - 60*x**2 - 4*x + 6

def objective_function_derivative(x):
    """目标函数的导数 f'(x) = 3x^2 - 120x - 4"""
    return 3*x**2 - 120*x - 4

class HillClimbing:
    """爬山算法"""
    def __init__(self, search_space=[0, 100], max_iter=1000):
        self.search_space = search_space
        self.max_iter = max_iter

    def run(self):
        current_x = np.random.uniform(self.search_space[0], self.search_space[1])
        current_energy = objective_function(current_x)

        history_x = [current_x]
        history_energy = [current_energy]

        for _ in range(self.max_iter):
            # 生成邻域解
            neighbor_x = current_x + np.random.uniform(-1, 1)
            neighbor_x = np.clip(neighbor_x, self.search_space[0], self.search_space[1])
            neighbor_energy = objective_function(neighbor_x)

            # 爬山：只接受更优的解
            if neighbor_energy < current_energy:
                current_x = neighbor_x
                current_energy = neighbor_energy

            history_x.append(current_x)
            history_energy.append(current_energy)

        return current_x, current_energy, history_x, history_energy

class GradientDescent:
    """梯度下降算法"""
    def __init__(self, search_space=[0, 100], learning_rate=0.01, max_iter=1000):
        self.search_space = search_space
        self.learning_rate = learning_rate
        self.max_iter = max_iter

    def run(self):
        current_x = np.random.uniform(self.search_space[0], self.search_space[1])
        current_energy = objective_function(current_x)

        history_x = [current_x]
        history_energy = [current_energy]

        for _ in range(self.max_iter):
            # 计算梯度
            gradient = objective_function_derivative(current_x)

            # 梯度下降步
            new_x = current_x - self.learning_rate * gradient
            new_x = np.clip(new_x, self.search_space[0], self.search_space[1])

            current_x = new_x
            current_energy = objective_function(current_x)

            history_x.append(current_x)
            history_energy.append(current_energy)

        return current_x, current_energy, history_x, history_energy

class SimulatedAnnealing:
    """模拟退火算法"""
    def __init__(self, init_temp=1000, final_temp=10, cool_rate=1, num_iter=50):
        self.init_temp = init_temp
        self.final_temp = final_temp
        self.cool_rate = cool_rate
        self.num_iter = num_iter
        self.search_space = [0, 100]

    def generate_neighbor(self, current_x, current_temp):
        delta = np.random.uniform(-0.055, 0.055) * current_temp
        neighbor_x = current_x + delta
        neighbor_x = np.clip(neighbor_x, self.search_space[0], self.search_space[1])
        return neighbor_x

    def metropolis_criterion(self, delta_energy, current_temp):
        if delta_energy < 0:
            return True
        else:
            probability = np.exp(-delta_energy / current_temp)
            return np.random.random() < probability

    def cooling_schedule(self, iteration):
        return self.init_temp / (1 + self.cool_rate * iteration)

    def run(self):
        current_x = np.random.uniform(self.search_space[0], self.search_space[1])
        current_energy = objective_function(current_x)

        best_x = current_x
        best_energy = current_energy

        history_x = []
        history_energy = []

        iteration = 0
        current_temp = self.init_temp

        while current_temp > self.final_temp:
            for _ in range(self.num_iter):
                neighbor_x = self.generate_neighbor(current_x, current_temp)
                neighbor_energy = objective_function(neighbor_x)

                delta_energy = neighbor_energy - current_energy

                if self.metropolis_criterion(delta_energy, current_temp):
                    current_x = neighbor_x
                    current_energy = neighbor_energy

                if current_energy < best_energy:
                    best_x = current_x
                    best_energy = current_energy

                history_x.append(current_x)
                history_energy.append(current_energy)

            iteration += 1
            current_temp = self.cooling_schedule(iteration)

        return best_x, best_energy, history_x, history_energy

def compare_algorithms():
    """对比三种算法"""
    print("=" * 70)
    print("Comparison: Simulated Annealing, Hill Climbing, Gradient Descent")
    print("=" * 70)

    num_runs = 5

    # 存储多次运行结果
    sa_results = []
    hc_results = []
    gd_results = []

    for run in range(num_runs):
        print(f"\nRun {run + 1}:")
        print("-" * 70)

        # 模拟退火
        sa = SimulatedAnnealing(init_temp=1000, final_temp=10, cool_rate=1, num_iter=50)
        sa_x, sa_energy, sa_hist_x, sa_hist_e = sa.run()
        sa_results.append((sa_x, sa_energy))
        print(f"SA:    x = {sa_x:.4f}, f(x) = {sa_energy:.4f}, iters = {len(sa_hist_e)}")

        # 爬山法
        hc = HillClimbing(max_iter=1000)
        hc_x, hc_energy, hc_hist_x, hc_hist_e = hc.run()
        hc_results.append((hc_x, hc_energy))
        print(f"HC:    x = {hc_x:.4f}, f(x) = {hc_energy:.4f}, iters = {len(hc_hist_e)}")

        # 梯度下降
        gd = GradientDescent(learning_rate=0.01, max_iter=1000)
        gd_x, gd_energy, gd_hist_x, gd_hist_e = gd.run()
        gd_results.append((gd_x, gd_energy))
        print(f"GD:    x = {gd_x:.4f}, f(x) = {gd_energy:.4f}, iters = {len(gd_hist_e)}")

    # 统计平均结果
    print("\n" + "=" * 70)
    print("Average Results over 5 Runs")
    print("=" * 70)

    sa_avg_x = np.mean([r[0] for r in sa_results])
    sa_avg_energy = np.mean([r[1] for r in sa_results])
    sa_std_energy = np.std([r[1] for r in sa_results])

    hc_avg_x = np.mean([r[0] for r in hc_results])
    hc_avg_energy = np.mean([r[1] for r in hc_results])
    hc_std_energy = np.std([r[1] for r in hc_results])

    gd_avg_x = np.mean([r[0] for r in gd_results])
    gd_avg_energy = np.mean([r[1] for r in gd_results])
    gd_std_energy = np.std([r[1] for r in gd_results])

    print(f"\n{'Algorithm':<12} {'Avg x':<12} {'Avg f(x)':<16} {'Std Dev':<12}")
    print("-" * 70)
    print(f"{'SA':<12} {sa_avg_x:<12.4f} {sa_avg_energy:<16.4f} {sa_std_energy:<12.4f}")
    print(f"{'HC':<12} {hc_avg_x:<12.4f} {hc_avg_energy:<16.4f} {hc_std_energy:<12.4f}")
    print(f"{'GD':<12} {gd_avg_x:<12.4f} {gd_avg_energy:<16.4f} {gd_std_energy:<12.4f}")

    # 可视化对比
    print("\nGenerating comparison plots...")
    visualize_comparison(sa_results, hc_results, gd_results)

    return sa_results, hc_results, gd_results

def visualize_comparison(sa_results, hc_results, gd_results):
    """绘制算法对比图表"""

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 绘制目标函数
    x = np.linspace(0, 100, 1000)
    y = objective_function(x)

    # 1. 目标函数曲线
    axes[0, 0].plot(x, y, 'b-', linewidth=2, label='f(x)')

    # 2. 散点图：三种算法的最终解
    sa_x_vals = [r[0] for r in sa_results]
    sa_y_vals = [r[1] for r in sa_results]
    hc_x_vals = [r[0] for r in hc_results]
    hc_y_vals = [r[1] for r in hc_results]
    gd_x_vals = [r[0] for r in gd_results]
    gd_y_vals = [r[1] for r in gd_results]

    axes[0, 0].scatter(sa_x_vals, sa_y_vals, c='red', s=100, marker='*',
                       label='SA Result', edgecolors='darkred', linewidth=1.5)
    axes[0, 0].scatter(hc_x_vals, hc_y_vals, c='green', s=80, marker='s',
                       label='HC Result', edgecolors='darkgreen', linewidth=1.5)
    axes[0, 0].scatter(gd_x_vals, gd_y_vals, c='orange', s=80, marker='^',
                       label='GD Result', edgecolors='darkorange', linewidth=1.5)

    axes[0, 0].set_xlabel('x', fontsize=11)
    axes[0, 0].set_ylabel('f(x)', fontsize=11)
    axes[0, 0].set_title('Algorithm Results Comparison (5 Runs)', fontsize=12, fontweight='bold')
    axes[0, 0].legend(fontsize=10)
    axes[0, 0].grid(True, alpha=0.3)

    # 3. 函数值分布箱线图
    data_to_plot = [sa_y_vals, hc_y_vals, gd_y_vals]
    bp = axes[0, 1].boxplot(data_to_plot, labels=['SA', 'HC', 'GD'], patch_artist=True)

    colors = ['lightcoral', 'lightgreen', 'lightyellow']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)

    axes[0, 1].set_ylabel('f(x)', fontsize=11)
    axes[0, 1].set_title('Distribution of f(x) (5 Runs)', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3, axis='y')

    # 4. x值分布箱线图
    data_x_plot = [sa_x_vals, hc_x_vals, gd_x_vals]
    bp_x = axes[1, 0].boxplot(data_x_plot, labels=['SA', 'HC', 'GD'], patch_artist=True)

    for patch, color in zip(bp_x['boxes'], colors):
        patch.set_facecolor(color)

    axes[1, 0].set_ylabel('x', fontsize=11)
    axes[1, 0].set_title('Distribution of x (5 Runs)', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3, axis='y')

    # 5. 稳定性对比（用标准差表示）
    algorithms = ['SA', 'HC', 'GD']
    std_values = [
        np.std(sa_y_vals),
        np.std(hc_y_vals),
        np.std(gd_y_vals)
    ]

    bars = axes[1, 1].bar(algorithms, std_values, color=colors, edgecolor=['darkred', 'darkgreen', 'darkorange'], linewidth=2)
    axes[1, 1].set_ylabel('Std Dev of f(x)', fontsize=11)
    axes[1, 1].set_title('Stability Comparison (Lower is Better)', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='y')

    # 添加数值标签
    for bar in bars:
        height = bar.get_height()
        axes[1, 1].text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.2f}', ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig('algorithm_comparison.png', dpi=150, bbox_inches='tight')
    print("Comparison plot saved as 'algorithm_comparison.png'")
    plt.show()

if __name__ == "__main__":
    sa_results, hc_results, gd_results = compare_algorithms()
