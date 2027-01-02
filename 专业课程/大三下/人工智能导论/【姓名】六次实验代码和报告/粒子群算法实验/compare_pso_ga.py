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


# ==================== PSO 部分 ====================
class Particle:
    """TSP粒子：位置为城市排列，速度为交换算子列表"""
    def __init__(self, n):
        self.n = n
        self.position = list(np.random.permutation(n))
        self.velocity = []
        self.pbest = self.position.copy()
        self.pbest_length = float('inf')

    def apply_swap(self, swap):
        i, j = swap
        self.position[i], self.position[j] = self.position[j], self.position[i]

    def apply_velocity(self, velocity):
        for swap in velocity:
            self.apply_swap(swap)


def subtract_positions(pos_a, pos_b):
    """计算 pos_a - pos_b：将pos_b通过一系列交换变为pos_a"""
    n = len(pos_a)
    a = pos_a.copy()
    b = pos_b.copy()
    swaps = []
    for i in range(n):
        if a[i] != b[i]:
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


def limit_velocity(velocity, vmax):
    if len(velocity) > vmax:
        return velocity[:vmax]
    return velocity


class PSO_TSP:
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
        self.run_time = 0

    def initialize(self):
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
        r1 = random.random()
        r2 = random.random()
        cognitive_swaps = subtract_positions(particle.pbest, particle.position)
        cognitive_swaps = multiply_coefficient(self.c1 * r1, cognitive_swaps)
        social_swaps = subtract_positions(self.gbest, particle.position)
        social_swaps = multiply_coefficient(self.c2 * r2, social_swaps)
        inertia_swaps = multiply_coefficient(self.w, particle.velocity)
        new_velocity = inertia_swaps + cognitive_swaps + social_swaps
        new_velocity = limit_velocity(new_velocity, self.vmax)
        particle.velocity = new_velocity
        particle.apply_velocity(new_velocity)

    def optimize(self):
        self.initialize()
        self.history = [self.gbest_length]
        start_time = time.time()
        for iteration in range(self.max_iter):
            for particle in self.particles:
                self.update_particle(particle)
                current_length = path_length(particle.position, self.dist_matrix)
                if current_length < particle.pbest_length:
                    particle.pbest = particle.position.copy()
                    particle.pbest_length = current_length
                if current_length < self.gbest_length:
                    self.gbest = particle.position.copy()
                    self.gbest_length = current_length
            self.history.append(self.gbest_length)
        self.run_time = time.time() - start_time
        return self.gbest, self.gbest_length, self.history


# ==================== GA 部分 ====================
class GA_TSP:
    def __init__(self, cities, pop_size=50, crossover_rate=0.8,
                 mutation_rate=0.05, max_iter=500, elitism=2):
        self.cities = cities
        self.n = len(cities)
        self.dist_matrix = compute_distance_matrix(cities)
        self.pop_size = pop_size
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.max_iter = max_iter
        self.elitism = elitism
        self.population = []
        self.fitness = []
        self.best_individual = None
        self.best_length = float('inf')
        self.history = []
        self.run_time = 0

    def initialize(self):
        self.population = []
        for _ in range(self.pop_size):
            individual = list(np.random.permutation(self.n))
            self.population.append(individual)
        self.evaluate()

    def evaluate(self):
        self.fitness = []
        for individual in self.population:
            length = path_length(individual, self.dist_matrix)
            fitness = 1.0 / length
            self.fitness.append(fitness)
            if length < self.best_length:
                self.best_length = length
                self.best_individual = individual.copy()

    def select(self):
        total_fitness = sum(self.fitness)
        if total_fitness == 0:
            return random.choice(self.population)
        pick = random.uniform(0, total_fitness)
        current = 0
        for i, fit in enumerate(self.fitness):
            current += fit
            if current >= pick:
                return self.population[i].copy()
        return self.population[-1].copy()

    def crossover(self, parent1, parent2):
        if random.random() > self.crossover_rate:
            return parent1.copy()
        n = len(parent1)
        start, end = sorted(random.sample(range(n), 2))
        child = [-1] * n
        child[start:end+1] = parent1[start:end+1]
        ptr = (end + 1) % n
        for gene in parent2[end+1:] + parent2[:end+1]:
            if gene not in child:
                child[ptr] = gene
                ptr = (ptr + 1) % n
        return child

    def mutate(self, individual):
        if random.random() < self.mutation_rate:
            i, j = random.sample(range(self.n), 2)
            individual[i], individual[j] = individual[j], individual[i]
        return individual

    def evolve(self):
        self.initialize()
        self.history = [self.best_length]
        start_time = time.time()
        for iteration in range(self.max_iter):
            new_population = []
            sorted_indices = np.argsort(self.fitness)[::-1]
            for i in range(self.elitism):
                new_population.append(self.population[sorted_indices[i]].copy())
            while len(new_population) < self.pop_size:
                parent1 = self.select()
                parent2 = self.select()
                child = self.crossover(parent1, parent2)
                child = self.mutate(child)
                new_population.append(child)
            self.population = new_population
            self.evaluate()
            self.history.append(self.best_length)
        self.run_time = time.time() - start_time
        return self.best_individual, self.best_length, self.history


def compare_algorithms(num_runs=5):
    """对比PSO和GA在相同TSP实例上的表现"""
    print("=" * 70)
    print("PSO与遗传算法求解TSP对比实验")
    print("=" * 70)

    n = 20
    cities = generate_cities(n, seed=42)
    print(f"\n实验设置:")
    print(f"  城市数量: {n}")
    print(f"  独立运行次数: {num_runs}")
    print(f"  最大迭代次数: 500")

    pso_results = []
    ga_results = []

    for run in range(num_runs):
        print(f"\n第 {run + 1} 次运行:")
        print("-" * 50)

        # PSO
        random.seed(run)
        np.random.seed(run)
        pso = PSO_TSP(cities, num_particles=30, w=0.8, c1=2.0, c2=2.0,
                      vmax=10, max_iter=500)
        pso_path, pso_length, pso_hist = pso.optimize()
        pso_results.append((pso_length, pso.run_time, pso_hist))
        print(f"PSO: 最优长度 = {pso_length:.4f}, 运行时间 = {pso.run_time:.4f}s")

        # GA
        random.seed(run)
        np.random.seed(run)
        ga = GA_TSP(cities, pop_size=50, crossover_rate=0.8,
                    mutation_rate=0.05, max_iter=500, elitism=2)
        ga_path, ga_length, ga_hist = ga.evolve()
        ga_results.append((ga_length, ga.run_time, ga_hist))
        print(f"GA:  最优长度 = {ga_length:.4f}, 运行时间 = {ga.run_time:.4f}s")

    # 统计分析
    pso_lengths = [r[0] for r in pso_results]
    pso_times = [r[1] for r in pso_results]
    ga_lengths = [r[0] for r in ga_results]
    ga_times = [r[1] for r in ga_results]

    print("\n" + "=" * 70)
    print("统计结果对比")
    print("=" * 70)
    print(f"\n{'指标':<20} {'PSO':<20} {'GA':<20}")
    print("-" * 60)
    print(f"{'最优解平均值':<20} {np.mean(pso_lengths):<20.4f} {np.mean(ga_lengths):<20.4f}")
    print(f"{'最优解标准差':<20} {np.std(pso_lengths):<20.4f} {np.std(ga_lengths):<20.4f}")
    print(f"{'最优解最小值':<20} {np.min(pso_lengths):<20.4f} {np.min(ga_lengths):<20.4f}")
    print(f"{'平均运行时间(s)':<20} {np.mean(pso_times):<20.4f} {np.mean(ga_times):<20.4f}")

    # 绘制对比图
    visualize_comparison(cities, pso_results, ga_results)

    return pso_results, ga_results


def visualize_comparison(cities, pso_results, ga_results):
    """绘制PSO与GA的对比可视化"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 14))

    # 1. 收敛曲线对比（取第一次运行的结果）
    ax1 = axes[0, 0]
    pso_hist = pso_results[0][2]
    ga_hist = ga_results[0][2]
    ax1.plot(range(len(pso_hist)), pso_hist, 'b-', linewidth=2, label='PSO')
    ax1.plot(range(len(ga_hist)), ga_hist, 'g-', linewidth=2, label='遗传算法')
    ax1.set_xlabel('迭代次数', fontsize=12)
    ax1.set_ylabel('最优路径长度', fontsize=12)
    ax1.set_title('收敛曲线对比', fontsize=14)
    ax1.legend(fontsize=11)
    ax1.grid(True, alpha=0.3)

    # 2. 多次运行最优解分布箱线图
    ax2 = axes[0, 1]
    data = [[r[0] for r in pso_results], [r[0] for r in ga_results]]
    bp = ax2.boxplot(data, labels=['PSO', '遗传算法'], patch_artist=True)
    colors = ['lightblue', 'lightgreen']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
    ax2.set_ylabel('最优路径长度', fontsize=12)
    ax2.set_title('最优解分布对比', fontsize=14)
    ax2.grid(True, alpha=0.3, axis='y')

    # 3. 运行时间对比
    ax3 = axes[1, 0]
    pso_times = [r[1] for r in pso_results]
    ga_times = [r[1] for r in ga_results]
    x_pos = np.arange(2)
    means = [np.mean(pso_times), np.mean(ga_times)]
    stds = [np.std(pso_times), np.std(ga_times)]
    bars = ax3.bar(x_pos, means, yerr=stds, capsize=5,
                   color=['lightblue', 'lightgreen'], edgecolor=['blue', 'green'], linewidth=2)
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels(['PSO', '遗传算法'], fontsize=12)
    ax3.set_ylabel('运行时间 (秒)', fontsize=12)
    ax3.set_title('运行时间对比', fontsize=14)
    ax3.grid(True, alpha=0.3, axis='y')
    for bar, mean in zip(bars, means):
        ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height(),
                f'{mean:.3f}s', ha='center', va='bottom', fontsize=10)

    # 4. 算法特性对比雷达图
    ax4 = axes[1, 1]
    categories = ['参数数量', '收敛速度', '全局搜索能力', '实现复杂度', '离散问题适配']
    # 归一化评分（1-5分，越高越好）
    pso_scores = [4, 4, 3, 5, 3]  # PSO：参数少、收敛快、全局一般、实现简单、离散适配一般
    ga_scores = [2, 3, 4, 3, 4]   # GA：参数多、收敛慢、全局强、实现复杂、离散适配好

    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    pso_scores += pso_scores[:1]
    ga_scores += ga_scores[:1]
    angles += angles[:1]

    ax4 = plt.subplot(2, 2, 4, polar=True)
    ax4.plot(angles, pso_scores, 'b-o', linewidth=2, label='PSO')
    ax4.fill(angles, pso_scores, alpha=0.25, color='blue')
    ax4.plot(angles, ga_scores, 'g-o', linewidth=2, label='遗传算法')
    ax4.fill(angles, ga_scores, alpha=0.25, color='green')
    ax4.set_xticks(angles[:-1])
    ax4.set_xticklabels(categories, fontsize=11)
    ax4.set_title('算法特性对比', fontsize=14, pad=20)
    ax4.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)

    plt.tight_layout()
    plt.savefig('pso_ga_comparison.png', dpi=150, bbox_inches='tight')
    print("\n对比图已保存至: pso_ga_comparison.png")
    plt.show()


def main():
    compare_algorithms(num_runs=5)


if __name__ == "__main__":
    main()
