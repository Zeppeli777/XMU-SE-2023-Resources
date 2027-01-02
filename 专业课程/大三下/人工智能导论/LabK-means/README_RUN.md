# K-Means实验快速运行指南

## 文件说明

1. **kmeans_experiment.py** - K-Means算法实现和实验代码
2. **实验报告_K-Means聚类.md** - 详细的实验报告
3. **README_RUN.md** - 本运行指南

## 快速开始

### 方式一：使用VS Code运行（推荐）

1. 在VS Code中打开 `kmeans_experiment.py`
2. 右键点击编辑区 → "Run Python File"
3. 或使用快捷键 `Ctrl+F5`

### 方式二：使用IDE（PyCharm等）

1. 打开PyCharm或其他IDE
2. 打开 `kmeans_experiment.py`
3. 右键选择 "Run" 或按 `Shift+F10`

### 方式三：使用Anaconda/Miniconda

如果系统中安装了Anaconda，使用以下命令：

```bash
# 激活环境
conda activate base

# 运行脚本
python kmeans_experiment.py
```

### 方式四：使用Jupyter Notebook

复制代码到Jupyter Notebook中运行（分段运行便于调试）

## 依赖包安装

如果需要手动安装依赖，使用以下命令：

```bash
# 使用pip
pip install numpy matplotlib scikit-learn

# 或使用conda
conda install numpy matplotlib scikit-learn
```

## 代码结构说明

### KMeans类
- `__init__()` - 初始化参数
- `fit()` - 训练模型
- `_calculate_sse()` - 计算SSE值
- `get_sse()` - 获取最终SSE

### 主要函数
- `main()` - 主实验流程
- `visualize_results()` - 生成可视化图表
- `calculate_silhouette_coefficient()` - 计算轮廓系数
- `map_labels_to_true_labels()` - 标签映射
- `calculate_consistency_rate()` - 计算一致率

## 输出结果

### 控制台输出
```
============================================================
K-Means聚类算法实验
============================================================

1. 数据集信息：
   - 样本数量: 150
   - 特征维度: 4
   - 类别数: 3
   - 特征名称: [...]

2. 肘部法实验 - K值选择：
   K=1: SSE=...
   K=2: SSE=...
   ...

3. K=3的K-Means聚类分析：

4. 聚类结果统计：
   - 最终SSE值: ...
   - 簇0的样本数: ...
   ...

5. 聚类中心坐标：
   簇0的中心: [...]
   ...

6. 轮廓系数（K=3）: ...

7. 与真实标签的一致率: ...%

8. 生成可视化结果...
   - 已保存可视化结果: kmeans_results.png

实验完成！
```

### 图表文件
- `kmeans_results.png` - 包含6个子图的可视化结果：
  1. 肘部法 SSE曲线
  2. K-Means聚类结果（PCA投影）
  3. 真实标签（PCA投影）
  4. 聚类结果（花瓣特征）
  5. 各簇样本数量分布
  6. 统计信息总结

## 自定义参数

修改 `kmeans_experiment.py` 中的参数来调整实验：

```python
# 改变K值
kmeans_final = KMeans(k=4, max_iter=300, random_state=42)

# 改变最大迭代次数
kmeans_final = KMeans(k=3, max_iter=500, random_state=42)

# 改变收敛容差（降低值会导致更严格的收敛条件）
kmeans_final = KMeans(k=3, max_iter=300, tol=1e-5)

# 改变随机种子（以获得不同的初始化）
kmeans_final = KMeans(k=3, max_iter=300, random_state=123)
```

## 故障排除

### 问题1：模块未找到错误
```
ModuleNotFoundError: No module named 'sklearn'
```
**解决**：安装scikit-learn
```bash
pip install scikit-learn
```

### 问题2：图表无法显示
**解决**：检查matplotlib是否安装，或改用保存文件的方式

### 问题3：Python环境配置
- 检查系统Python路径
- 在VS Code中选择正确的Python解释器
- 或使用虚拟环境

## 实验涵盖内容

✓ K-Means算法从零实现
✓ 初始化、分配、更新、收敛过程
✓ SSE计算和肘部法K值选择
✓ 轮廓系数计算
✓ PCA降维可视化
✓ 标签映射和一致率计算
✓ 与真实分类的对比分析
✓ 医学应用探讨

## 参考资源

- K-Means算法详细说明：见实验报告
- Iris数据集：sklearn.datasets.load_iris()
- 可视化库使用：matplotlib官方文档
- 降维方法：scikit-learn PCA文档

---

**准备好了吗？运行脚本开始实验吧！**
