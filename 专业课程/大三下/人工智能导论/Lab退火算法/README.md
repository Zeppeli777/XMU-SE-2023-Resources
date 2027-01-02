# 模拟退火算法实验 - 运行说明

## 文件说明

- `simulated_annealing.py` - 核心算法实现
- `实验报告.md` - 完整的实验报告  
- `README.md` - 本文件

## 环境要求

- Python 3.7+
- NumPy
- Matplotlib

## 安装依赖

```bash
pip install numpy matplotlib
```

## 运行方式

### 方式一：Windows 命令提示符

```cmd
cd C:\Users\86158\Desktop\人工智能导论\Lab退火算法
python simulated_annealing.py
```

### 方式二：PowerShell

```powershell
cd "C:\Users\86158\Desktop\人工智能导论\Lab退火算法"
python simulated_annealing.py
```

### 方式三：在IDE中运行

在 PyCharm、VS Code 或其他IDE中打开 `simulated_annealing.py` 并运行

## 程序输出说明

程序会输出：

1. **算法执行结果**
   - 全局最优解的x值和f(x)值
   - 迭代总次数

2. **收敛过程**
   - 最后10次迭代的温度、x值和函数值变化

3. **可视化图表**
   - 左图：展示目标函数曲线和找到的最优解位置
   - 右图：最优解周围函数的细节图
   - 保存为 `simulated_annealing_result.png`

## 代码结构

### SimulatedAnnealing 类

主要方法：

| 方法 | 功能 |
|-----|------|
| `__init__()` | 初始化参数 |
| `generate_neighbor()` | 生成邻域解 |
| `metropolis_criterion()` | 实现Metropolis接受准则 |
| `cooling_schedule()` | 慢速降温策略 |
| `run()` | 执行完整的SA算法 |
| `visualize()` | 绘制结果图表 |

### 关键参数

```python
init_temp=1000        # 初始温度
final_temp=10         # 终止温度  
cool_rate=1           # 降温速率参数
num_iter=50           # 每个温度下的迭代次数
```

## 修改参数

可以在 `main()` 函数中修改参数来观察对算法性能的影响：

```python
sa = SimulatedAnnealing(
    init_temp=1000,   # 改为其他值如 500, 2000 等
    final_temp=10,    # 改为其他值如 1, 100 等
    cool_rate=1,      # 改为其他值如 0.5, 2 等
    num_iter=50       # 改为其他值如 20, 100 等
)
```

## 实验参数建议

### 快速求解（探索能力可能不足）
```python
init_temp=500, final_temp=20, cool_rate=2, num_iter=30
```

### 均衡方案（推荐）
```python
init_temp=1000, final_temp=10, cool_rate=1, num_iter=50
```

### 深度搜索（计算量大但质量最好）
```python
init_temp=2000, final_temp=1, cool_rate=0.5, num_iter=100
```

## 常见问题

### Q1: 每次运行结果不同？
A: 这是正常的，SA算法有随机性。建议多次运行取平均值，或修改代码设置随机种子：
```python
np.random.seed(42)  # 添加到 main() 函数开头
```

### Q2: 如何验证答案是否正确？
A: 函数 f(x) = x³ - 60x² - 4x + 6 在 [0,100] 范围内的全局最小值应该在边界处。
可手工验证几个点：
- f(0) = 6
- f(100) ≈ 399606
- f(50) ≈ -99506

### Q3: 如何改进算法性能？
A: 参考实验报告中的"改进思考"部分，主要方向包括：
1. 自适应降温策略
2. 并行模拟退火
3. 改进的邻域搜索

## 预期结果

程序应该能够：
- ✓ 稳定找到函数在搜索空间内的全局最小值
- ✓ 生成清晰的函数曲线和最优解标记
- ✓ 显示逐次迭代的温度和解的变化过程
- ✓ 保存可视化结果为PNG图像

## 与其他算法的对比

可以编写额外代码来实现爬山法和梯度下降，与SA算法进行对比分析。
这将更深入地验证SA在避免局部最优方面的优势。
