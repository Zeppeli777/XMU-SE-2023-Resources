import numpy as np
import matplotlib.pyplot as plt
import random
import time

# 设置中文字体为SimHei
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


def generate_cities(n, seed=42):
    """随机生成n个城市的坐标"""
    np.random.seed(seed)
    cities = np.random.rand(n, 2) * 100
    return cities


def compute_distance_matrix(cities):
    """计算城市间的欧氏距离矩阵"""
    n = len(cities)
    dist_matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                dist_matrix[i][j] = np.linalg.norm(cities[i] - cities[j])
    return dist_matrix


def path_length(path, dist_matrix):
    """计算路径总长度"""
    length = 0
    n = len(path)
    for i in range(n):
        length += dist_matrix[path[i]][path[(i + 1) % n]]
    return length


class Particle:
    """TSP粒子：位置为城市排列，速度为交换算子列表"""
    def __init__(self, n):
        self.n = n
        self.position = list(np.random.permutation(n))
        self.velocity = []
        self.pbest = self.position.copy()
        self.pbest_length = float('inf')

    def apply_swap(self, swap):
        """应用单个交换算子 (i, j)"""
        i, j = swap
        self.position[i], self.position[j] = self.position[j], self.position[i]

    def apply_velocity(self, velocity):
        """应用速度（交换算子序列）"""
        for swap in velocity:
            self.apply_swap(swap)

    def copy_position(self):
        return self.position.copy()


def subtract_positions(pos_a, pos_b):
    """
    计算 pos_a - pos_b：将pos_b通过一系列交换变为pos_a
    返回交换算子列表
    """
    n = len(pos_a)
    a = pos_a.copy()
    b = pos_b.copy()
    swaps = []

    # 构建值到索引的映射
    for i in range(n):
        if a[i] != b[i]:
            # 在b中找到a[i]的位置
            j = b.index(a[i])
            swaps.append((i, j))
            b[i], b[j] = b[j], b[i]

    return swaps


def multiply_coefficient(coeff, swaps):
    """系数乘以交换序列：以概率coeff保留每个交换"""
    result = []
    for swap in swaps:
        if random.random() < coeff:
            result.append(swap)
    return result


def add_velocities(v1, v2):
    """速度相加：合并两个交换算子序列"""
    return v1 + v2


def limit_velocity(velocity, vmax):
    """限制速度大小（交换算子数量）"""
    if len(velocity) > vmax:
        return velocity[:vmax]
    return velocity


class PSO_TSP:
    """用于TSP的离散粒子群优化算法"""
    def __init__(self, cities, num_particles=30, w=0.8, c1=2.0, c2=2.0,
                 vmax=10, max_iter=500):
        self.cities = cities
        self.n = len(cities)
        self.dist_matrix = compute_distance_matrix(cities)
        self.num_particles = num_particles
        self.w = w
        self.c1 = c1
        self.c2 = c2
        self.vmax = vmax
        self.max_iter = max_iter

        self.particles = []
        self.gbest = None
        self.gbest_length = float('inf')
        self.history = []

    def initialize(self):
        """初始化粒子群"""
        self.particles = []
        for _ in range(self.num_particles):
            p = Particle(self.n)
            length = path_length(p.position, self.dist_matrix)
            p.pbest = p.position.copy()
            p.pbest_length = length

            if length < self.gbest_length:
                self.gbest = p.position.copy()
                self.gbest_length = length

            self.particles.append(p)

    def update_particle(self, particle):
        """更新单个粒子的速度和位置"""
        r1 = random.random()
        r2 = random.random()

        # 计算认知分量：pbest - current
        cognitive_swaps = subtract_positions(particle.pbest, particle.position)
        cognitive_swaps = multiply_coefficient(self.c1 * r1, cognitive_swaps)

        # 计算社会分量：gbest - current
        social_swaps = subtract_positions(self.gbest, particle.position)
        social_swaps = multiply_coefficient(self.c2 * r2, social_swaps)

        # 惯性分量：以概率w保留原速度中的交换
        inertia_swaps = multiply_coefficient(self.w, particle.velocity)

        # 新速度 = 惯性 + 认知 + 社会
        new_velocity = add_velocities(inertia_swaps, cognitive_swaps)
        new_velocity = add_velocities(new_velocity, social_swaps)
        new_velocity = limit_velocity(new_velocity, self.vmax)

        particle.velocity = new_velocity

        # 应用速度更新位置
        particle.apply_velocity(new_velocity)

    def optimize(self):
        """执行PSO优化"""
        self.initialize()
        self.history = [self.gbest_length]

        start_time = time.time()

        for iteration in range(self.max_iter):
            for particle in self.particles:
                self.update_particle(particle)

                # 计算新位置的适应度
                current_length = path_length(particle.position, self.dist_matrix)

                # 更新个体最优
                if current_length < particle.pbest_length:
                    particle.pbest = particle.position.copy()
                    particle.pbest_length = current_length

                # 更新全局最优
                if current_length < self.gbest_length:
                    self.gbest = particle.position.copy()
                    self.gbest_length = current_length

            self.history.append(self.gbest_length)

            # 每50代打印一次
            if (iteration + 1) % 50 == 0:
                print(f"迭代 {iteration + 1}: 最优路径长度 = {self.gbest_length:.4f}")

        end_time = time.time()
        self.run_time = end_time - start_time

        return self.gbest, self.gbest_length, self.history

    def visualize(self, save_path='pso_tsp_result.png'):
        """可视化最优路径和收敛曲线"""
        fig, axes = plt.subplots(1, 2, figsize=(16, 7))

        # 左图：城市坐标及最优路径
        ax1 = axes[0]
        best_path = self.gbest + [self.gbest[0]]
        x = [self.cities[i][0] for i in best_path]
        y = [self.cities[i][1] for i in best_path]

        ax1.plot(x, y, 'b-', linewidth=1.5, marker='o', markersize=8,
                 markerfacecolor='red', markeredgecolor='darkred')

        # 标注城市编号
        for i, (xi, yi) in enumerate(self.cities):
            ax1.text(xi + 1, yi + 1, str(i), fontsize=10, color='darkgreen')

        ax1.set_xlabel('X 坐标', fontsize=12)
        ax1.set_ylabel('Y 坐标', fontsize=12)
        ax1.set_title(f'PSO最优路径 (长度={self.gbest_length:.4f})', fontsize=14)
        ax1.grid(True, alpha=0.3)
        ax1.set_aspect('equal')

        # 右图：收敛曲线
        ax2 = axes[1]
        ax2.plot(range(len(self.history)), self.history, 'b-', linewidth=2)
        ax2.set_xlabel('迭代次数', fontsize=12)
        ax2.set_ylabel('最优路径长度', fontsize=12)
        ax2.set_title('PSO收敛曲线', fontsize=14)
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"可视化结果已保存至: {save_path}")
        plt.show()


def main():
    print("=" * 60)
    print("粒子群优化算法求解TSP问题")
    print("=" * 60)

    # 生成20个城市
    n = 20
    cities = generate_cities(n, seed=42)
    print(f"\n生成 {n} 个城市坐标")

    # 创建PSO求解器
    pso = PSO_TSP(
        cities=cities,
        num_particles=30,
        w=0.8,
        c1=2.0,
        c2=2.0,
        vmax=10,
        max_iter=500
    )

    print("\n开始PSO优化...")
    best_path, best_length, history = pso.optimize()

    print("\n" + "=" * 60)
    print("PSO优化结果")
    print("=" * 60)
    print(f"最优路径: {best_path}")
    print(f"最短路径长度: {best_length:.4f}")
    print(f"运行时间: {pso.run_time:.4f} 秒")
    print(f"总迭代次数: {len(history) - 1}")

    # 可视化
    pso.visualize('pso_tsp_result.png')

    return best_path, best_length, history


if __name__ == "__main__":
    main()
