import numpy as np
import matplotlib.pyplot as plt

# 设置随机种子以确保结果可复现
np.random.seed(42)

# 目标函数
def objective_function(x):
    return x**3 - 60*x**2 - 4*x + 6

# 模拟退火算法
class SimulatedAnnealing:
    def __init__(self, init_temp=1000, final_temp=10, cool_rate=1, num_iter=50):
        self.init_temp = init_temp
        self.final_temp = final_temp
        self.cool_rate = cool_rate
        self.num_iter = num_iter
        self.search_space = [0, 100]

    def generate_neighbor(self, current_x, current_temp):
        """生成邻域解，扰动幅度与温度相关"""
        delta = np.random.uniform(-0.055, 0.055) * current_temp
        neighbor_x = current_x + delta
        # 裁剪到搜索空间
        neighbor_x = np.clip(neighbor_x, self.search_space[0], self.search_space[1])
        return neighbor_x

    def metropolis_criterion(self, delta_energy, current_temp):
        """Metropolis接受准则"""
        if delta_energy < 0:
            return True
        else:
            probability = np.exp(-delta_energy / current_temp)
            return np.random.random() < probability

    def cooling_schedule(self, iteration):
        """慢速降温策略"""
        return self.init_temp / (1 + self.cool_rate * iteration)

    def run(self):
        """执行模拟退火算法"""
        # 随机初始解
        current_x = np.random.uniform(self.search_space[0], self.search_space[1])
        current_energy = objective_function(current_x)

        # 记录最优解
        best_x = current_x
        best_energy = current_energy

        # 记录历史
        history_x = []
        history_energy = []
        history_temp = []

        iteration = 0
        current_temp = self.init_temp

        while current_temp > self.final_temp:
            for _ in range(self.num_iter):
                # 生成邻域解
                neighbor_x = self.generate_neighbor(current_x, current_temp)
                neighbor_energy = objective_function(neighbor_x)

                # 计算能量差
                delta_energy = neighbor_energy - current_energy

                # Metropolis准则
                if self.metropolis_criterion(delta_energy, current_temp):
                    current_x = neighbor_x
                    current_energy = neighbor_energy

                # 更新最优解
                if current_energy < best_energy:
                    best_x = current_x
                    best_energy = current_energy

                # 记录
                history_x.append(current_x)
                history_energy.append(current_energy)
                history_temp.append(current_temp)

            # 降温
            iteration += 1
            current_temp = self.cooling_schedule(iteration)

        return best_x, best_energy, history_x, history_energy, history_temp

    def visualize(self, best_x, best_energy):
        """绘制目标函数曲线和最优解"""
        x = np.linspace(self.search_space[0], self.search_space[1], 1000)
        y = objective_function(x)

        plt.figure(figsize=(12, 5))

        # 左图：目标函数及最优解
        plt.subplot(1, 2, 1)
        plt.plot(x, y, 'b-', label='f(x) = x³ - 60x² - 4x + 6')
        plt.plot(best_x, best_energy, 'r*', markersize=15, label=f'Optimal: x={best_x:.2f}, f(x)={best_energy:.2f}')
        plt.xlabel('x')
        plt.ylabel('f(x)')
        plt.title('Objective Function & SA Optimal Solution')
        plt.grid(True, alpha=0.3)
        plt.legend()

        # 右图：函数细节
        plt.subplot(1, 2, 2)
        plt.plot(x, y, 'b-')
        plt.plot(best_x, best_energy, 'r*', markersize=15)
        plt.xlabel('x')
        plt.ylabel('f(x)')
        plt.title('Function Shape Around Optimal Solution')
        plt.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('simulated_annealing_result.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("Plot saved as 'simulated_annealing_result.png'")

def main():
    print("=" * 60)
    print("Simulated Annealing for Univariate Function Minimization")
    print("=" * 60)

    # 初始化模拟退火算法
    sa = SimulatedAnnealing(init_temp=1000, final_temp=10, cool_rate=1, num_iter=50)

    # 运行算法
    print("\nRunning Simulated Annealing...")
    best_x, best_energy, history_x, history_energy, history_temp = sa.run()

    # 输出结果
    print("\n" + "=" * 60)
    print("Results")
    print("=" * 60)
    print(f"Global Optimum: x = {best_x:.6f}")
    print(f"Minimum Value: f(x) = {best_energy:.6f}")
    print(f"Total Iterations: {len(history_x)}")

    # 输出最后10次迭代的过程
    print("\n" + "=" * 60)
    print("Last 10 Iterations (Temperature & Solution)")
    print("=" * 60)
    print(f"{'Iter':<6} {'Temp':<12} {'x':<12} {'f(x)':<12}")
    print("-" * 42)

    start_idx = max(0, len(history_x) - 10)
    for i in range(start_idx, len(history_x)):
        print(f"{i+1:<6} {history_temp[i]:<12.4f} {history_x[i]:<12.6f} {history_energy[i]:<12.6f}")

    # 可视化
    print("\n" + "=" * 60)
    print("Generating visualization...")
    sa.visualize(best_x, best_energy)

    return best_x, best_energy

if __name__ == "__main__":
    main()
