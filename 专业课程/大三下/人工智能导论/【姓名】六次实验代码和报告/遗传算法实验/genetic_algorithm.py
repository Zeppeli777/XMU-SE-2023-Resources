import numpy as np
import matplotlib.pyplot as plt

# 固定随机种子，使结果可复现（如需每次不同结果，注释掉此行）
np.random.seed(42)

# 设置参数
LOWER_BOUND = 0
UPPER_BOUND = 50
PRECISION = 1e-5
POPULATION_SIZE = 100
GENERATIONS = 200
CROSSOVER_RATE = 0.8
MUTATION_RATE = 0.01

# 计算二进制码长
def calculate_binary_length(lower, upper, precision):
    """根据精度要求计算二进制串长度"""
    n = np.ceil(np.log2((upper - lower) / precision + 1))
    return int(n)

BINARY_LENGTH = calculate_binary_length(LOWER_BOUND, UPPER_BOUND, PRECISION)

def target_function(x):
    """目标函数: f(x) = |x * sin(x) * cos(2x) - 2x * sin(3x) + 3x * sin(4x)|"""
    return abs(x * np.sin(x) * np.cos(2*x) - 2*x * np.sin(3*x) + 3*x * np.sin(4*x))

def decode(chromosome):
    """将二进制染色体解码为十进制实数"""
    # 将二进制串转换为十进制
    decimal_value = int(''.join(map(str, chromosome)), 2)
    # 映射到[LOWER_BOUND, UPPER_BOUND]
    x = LOWER_BOUND + decimal_value * (UPPER_BOUND - LOWER_BOUND) / (2**BINARY_LENGTH - 1)
    return x

def encode(x):
    """将实数编码为二进制染色体"""
    # 计算在[0, 1]中的相对位置
    relative_pos = (x - LOWER_BOUND) / (UPPER_BOUND - LOWER_BOUND)
    # 转换为十进制整数
    decimal_value = int(relative_pos * (2**BINARY_LENGTH - 1))
    # 转换为二进制字符串，然后转换为列表
    binary_str = bin(decimal_value)[2:].zfill(BINARY_LENGTH)
    return [int(bit) for bit in binary_str]

def initialize_population(size):
    """随机初始化种群"""
    population = []
    for _ in range(size):
        chromosome = [np.random.randint(0, 2) for _ in range(BINARY_LENGTH)]
        population.append(chromosome)
    return population

def fitness(chromosome):
    """适应度函数"""
    x = decode(chromosome)
    return target_function(x)

def evaluate_population(population):
    """计算种群中所有个体的适应度"""
    return [fitness(individual) for individual in population]

def roulette_wheel_selection(population, fitness_values):
    """轮盘赌选择"""
    # 防止适应度全为0
    fitness_values = np.array(fitness_values, dtype=float)
    if fitness_values.sum() == 0:
        fitness_values = fitness_values + 1

    # 计算选择概率
    probabilities = fitness_values / fitness_values.sum()
    # 累计概率
    cumulative_prob = np.cumsum(probabilities)

    selected_indices = []
    for _ in range(len(population)):
        r = np.random.random()
        for i, cum_prob in enumerate(cumulative_prob):
            if r <= cum_prob:
                selected_indices.append(i)
                break

    return [population[i] for i in selected_indices]

def single_point_crossover(parent1, parent2):
    """单点交叉"""
    if np.random.random() > CROSSOVER_RATE:
        return [parent1[:], parent2[:]]

    # 随机选择交叉点
    crossover_point = np.random.randint(1, BINARY_LENGTH)
    child1 = parent1[:crossover_point] + parent2[crossover_point:]
    child2 = parent2[:crossover_point] + parent1[crossover_point:]
    return [child1, child2]

def mutation(chromosome):
    """变异操作"""
    mutated = chromosome[:]
    for i in range(BINARY_LENGTH):
        if np.random.random() < MUTATION_RATE:
            mutated[i] = 1 - mutated[i]
    return mutated

def genetic_algorithm():
    """主遗传算法"""
    # 初始化种群
    population = initialize_population(POPULATION_SIZE)

    best_fitness_history = []
    avg_fitness_history = []
    best_solution = None
    best_value = -float('inf')

    print(f"Binary Length: {BINARY_LENGTH}")
    print(f"Population Size: {POPULATION_SIZE}")
    print(f"Crossover Rate: {CROSSOVER_RATE}")
    print(f"Mutation Rate: {MUTATION_RATE}")
    print(f"Generations: {GENERATIONS}\n")

    for generation in range(GENERATIONS):
        # 评估适应度
        fitness_values = evaluate_population(population)

        # 记录最优和平均适应度
        max_fitness = max(fitness_values)
        avg_fitness = np.mean(fitness_values)
        best_fitness_history.append(max_fitness)
        avg_fitness_history.append(avg_fitness)

        # 更新全局最优解
        max_idx = fitness_values.index(max_fitness)
        if max_fitness > best_value:
            best_value = max_fitness
            best_solution = population[max_idx][:]

        # 每10代打印信息
        if (generation + 1) % 10 == 0:
            best_x = decode(best_solution)
            print(f"Generation {generation + 1}: Best Fitness = {best_value:.6f}, x = {best_x:.6f}")

        # 轮盘赌选择
        selected_population = roulette_wheel_selection(population, fitness_values)

        # 交叉和变异
        new_population = []
        for i in range(0, POPULATION_SIZE, 2):
            if i + 1 < POPULATION_SIZE:
                parent1, parent2 = selected_population[i], selected_population[i + 1]
                child1, child2 = single_point_crossover(parent1, parent2)
                child1 = mutation(child1)
                child2 = mutation(child2)
                new_population.append(child1)
                new_population.append(child2)
            else:
                child = mutation(selected_population[i][:])
                new_population.append(child)

        population = new_population

    # 最终评估
    final_fitness_values = evaluate_population(population)
    final_max_fitness = max(final_fitness_values)
    final_max_idx = final_fitness_values.index(final_max_fitness)

    if final_max_fitness > best_value:
        best_value = final_max_fitness
        best_solution = population[final_max_idx][:]

    best_x = decode(best_solution)

    print(f"\n{'='*50}")
    print(f"Genetic Algorithm Optimization Result")
    print(f"{'='*50}")
    print(f"Maximum Value Found: {best_value:.8f}")
    print(f"Corresponding x: {best_x:.8f}")
    print(f"Verification: f({best_x:.8f}) = {target_function(best_x):.8f}")

    return best_value, best_x, best_fitness_history, avg_fitness_history

def plot_convergence(best_fitness_history, avg_fitness_history):
    """绘制收敛曲线"""
    generations = range(1, len(best_fitness_history) + 1)

    plt.figure(figsize=(12, 6))

    # 绘制最优适应度曲线
    plt.plot(generations, best_fitness_history, 'b-', linewidth=2, label='best fitness')
    plt.plot(generations, avg_fitness_history, 'r--', linewidth=2, label='average fitness')

    plt.xlabel('Generation', fontsize=12)
    plt.ylabel('Fitness', fontsize=12)
    plt.title('Genetic Algorithm Convergence Curve', fontsize=14)
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('convergence_curve.png', dpi=300, bbox_inches='tight')
    print(f"\nconvergence curve saved as 'convergence_curve.png'")
    plt.show()

def plot_target_function():
    """绘制目标函数"""
    x = np.linspace(LOWER_BOUND, UPPER_BOUND, 1000)
    y = [target_function(xi) for xi in x]

    plt.figure(figsize=(12, 6))
    plt.plot(x, y, 'b-', linewidth=2)
    plt.xlabel('x', fontsize=12)
    plt.ylabel('f(x)', fontsize=12)
    plt.title('target function: f(x) = |x·sin(x)·cos(2x) - 2x·sin(3x) + 3x·sin(4x)|', fontsize=14)
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('target_function.png', dpi=300, bbox_inches='tight')
    print(f"target function graph saved as 'target_function.png'")
    plt.show()

if __name__ == '__main__':
    # 绘制目标函数
    plot_target_function()

    # 运行遗传算法
    best_value, best_x, best_fitness_history, avg_fitness_history = genetic_algorithm()

    # 绘制收敛曲线
    plot_convergence(best_fitness_history, avg_fitness_history)
