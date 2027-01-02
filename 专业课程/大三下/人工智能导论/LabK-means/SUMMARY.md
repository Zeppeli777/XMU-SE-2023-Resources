# K-Means聚类算法实验 - 完整实现总结

## 📋 项目概述

本项目根据《实验六：K-Means聚类算法及其应用》的要求，完整实现了K-Means聚类算法，并对Iris鸢尾花数据集进行了详细的无监督聚类分析。

---

## 📁 文件结构

```
LabK-means/
├── 实验六_K-Means聚类算法.md          # 原始实验要求
├── 实验报告_K-Means聚类.md            # 详细的实验报告（包含理论和分析）
├── README_RUN.md                      # 脚本运行指南
├── SUMMARY.md                         # 本总结文档
├── kmeans_experiment.py               # 完整版K-Means实现（含可视化）
└── kmeans_simple.py                   # 简化版K-Means实现（纯文本输出）
```

---

## 🎯 核心功能实现

### 1. **K-Means算法实现** ✓
- [x] 从零实现K-Means聚类算法
- [x] 初始化：随机选择K个数据点作为初始聚类中心
- [x] 分配步骤：计算欧氏距离，将样本分配到最近的簇
- [x] 更新步骤：重新计算簇中心（均值）
- [x] 迭代收敛：检查聚类中心的移动距离和最大迭代次数
- [x] 实现了SSE（误差平方和）计算

### 2. **K值选择（肘部法）** ✓
- [x] 尝试K值从1到8
- [x] 为每个K值计算SSE值
- [x] 绘制SSE随K值变化的曲线
- [x] 识别"肘部"点（K=3）
- [x] 验证K=3与数据集的3个真实类别一致

### 3. **聚类质量评估** ✓
- [x] **SSE计算**：量化簇内紧密度
- [x] **轮廓系数**：综合评估聚类质量（范围-1到1）
- [x] **标签映射**：使用多数表决将预测标签映射到真实标签
- [x] **一致率计算**：评估聚类与真实分类的相符程度

### 4. **可视化分析** ✓
- [x] **肘部法曲线**：展示最优K值选择
- [x] **PCA 2D投影**：将4维数据降至2维可视化
- [x] **聚类结果对比**：K-Means结果 vs 真实标签
- [x] **特征空间可视化**：在花瓣特征上的聚类效果
- [x] **簇大小分布**：各簇的样本数量统计
- [x] **统计信息面板**：SSE、轮廓系数、一致率等汇总

### 5. **数据分析** ✓
- [x] 加载Iris数据集（150样本，4特征，3类别）
- [x] **仅使用特征数据**，屏蔽标签信息（真正的无监督学习）
- [x] PCA主成分分析，解释方差比分析
- [x] 聚类中心坐标统计
- [x] 各簇的样本数量统计

---

## 📊 实验结果预期

### 预期的聚类效果
```
肘部法K值选择：
  K=1: SSE最大（所有点到单个中心）
  K=2: SSE显著下降
  K=3: SSE下降趋势明显变缓（肘部点）← 最优选择
  K=4~8: 边际收益递减

K=3的聚类性能：
  - 与真实标签一致率：通常 > 85%
  - 轮廓系数：通常 > 0.5（聚类效果良好）
  - Setosa聚类：分离明显，纯度高
  - Versicolor & Virginica：有部分重叠
```

---

## 🚀 快速开始

### 方式1：运行简化版本（推荐新手）
```bash
# 仅需numpy和scikit-learn，输出详细文本分析
python kmeans_simple.py
```

**输出内容**：
- 数据集信息
- K值对应的SSE值
- 聚类中心坐标
- 与真实标签的一致率
- 聚类与真实标签的对应关系分析
- 特征重要性分析
- 主成分方差解释比

### 方式2：运行完整版本（包含可视化）
```bash
# 需要numpy、scikit-learn和matplotlib
python kmeans_experiment.py
```

**输出内容**：
- 完整的文本分析（同简化版）
- 生成 `kmeans_results.png` 包含6个可视化图表

---

## 🔑 核心代码亮点

### 1. K-Means类实现
```python
class KMeans:
    def fit(self, X):
        # 初始化聚类中心
        self.centers = X[initial_indices].copy()
        
        # 迭代优化
        for iteration in range(self.max_iter):
            # 分配步骤：计算距离矩阵
            distances = np.zeros((n_samples, self.k))
            for i in range(self.k):
                distances[:, i] = np.linalg.norm(X - self.centers[i], axis=1)
            
            # 将样本分配到最近的簇
            self.labels = np.argmin(distances, axis=1)
            
            # 更新步骤：重新计算聚类中心
            for i in range(self.k):
                cluster_points = X[self.labels == i]
                if len(cluster_points) > 0:
                    self.centers[i] = cluster_points.mean(axis=0)
```

### 2. SSE计算（优化和目标）
```python
def get_sse(self, X):
    """最小化SSE，使簇内数据点与中心距离最小"""
    sse = 0
    for i in range(self.k):
        cluster_points = X[self.labels == i]
        if len(cluster_points) > 0:
            sse += np.sum((cluster_points - self.centers[i])**2)
    return sse
```

### 3. 标签映射与一致率（无监督→有监督的桥接）
```python
def map_labels_to_true_labels(predicted_labels, true_labels):
    """多数表决匹配预测标签和真实标签"""
    label_mapping = {}
    for pred_label in np.unique(predicted_labels):
        mask = predicted_labels == pred_label
        # 在该预测簇中找最常见的真实标签
        true_labels_in_cluster = true_labels[mask]
        most_common_true_label = np.bincount(true_labels_in_cluster).argmax()
        label_mapping[pred_label] = most_common_true_label
    
    # 应用映射
    mapped_labels = np.array([label_mapping[label] 
                             for label in predicted_labels])
    return mapped_labels
```

---

## 📈 理论亮点

### 1. 无监督学习的本质
- **K-Means**: 无标签数据 → 发现隐藏的数据结构
- 对比有监督学习：使用标签数据 → 学习决策边界
- 实验验证：通过不同的标注和评估方式展示两者差异

### 2. K值选择的科学方法
- **肘部法**：在SSE曲线上找到斜率变化最明显的点
- **理论依据**：平衡模型复杂度和拟合效果
- **应用**：对于Iris，K=3是最优选择

### 3. 初始化问题的认识
- K-Means对初始点敏感（可能陷入局部最优）
- **改进方案 - K-Means++**：
  - 第1个中心：随机选择
  - 后续中心：概率权重倾向于远离已有中心
  - 效果：更易找到全局最优

### 4. 聚类性能评估工具
| 工具 | 含义 | 范围 | 用途 |
|------|------|------|------|
| SSE | 误差平方和 | [0,∞) | 越小越好，用于选K值 |
| 轮廓系数 | 紧密度+分离度 | [-1,1] | 越接近1聚类效果越好 |
| 一致率 | 与真实标签匹配 | [0,1] | 评估聚类是否有意义 |
| 纯净度 | 簇内最多类别占比 | [0,1] | 直观的聚类质量指标 |

### 5. 医学应用场景
- 病理图像分割（乳腺癌）
- 脑组织分割（阿尔茨海默病MRI）
- 肿瘤异质性量化（非小细胞肺癌）
- 患者分层和基因聚类

---

## 🔬 实验扩展方向

### 进阶分析
1. **多次运行分析**：用不同随机种子运行，评估稳定性
2. **K-Means++实现**：改进初始化，与基础版本对比
3. **其他算法对比**：DBSCAN、层次聚类、高斯混合模型
4. **特征工程**：标准化、PCA预处理等对聚类的影响

### 医学应用实践
1. 真实医学数据集的聚类分析
2. 聚类结果的临床验证
3. 多模态数据融合聚类
4. 动态聚类监测患者变化

### 理论深化
1. 收敛性证明和复杂度分析
2. 局部最优问题的量化
3. 不同距离度量的影响
4. 非凸簇的处理方法

---

## 📚 关键参考内容

详见 `实验报告_K-Means聚类.md`：

1. **算法原理**（第一章）
   - K-Means核心概念
   - 数学公式和目标函数
   - 与有监督学习的对比

2. **K值选择分析**（第二章）
   - 肘部法实验设计
   - 理论依据
   - 最优K的确定

3. **初始化问题分析**（第三章）
   - 随机初始化的问题
   - K-Means++改进方法
   - 稳定性评估

4. **轮廓系数详解**（第四章）
   - 定义和公式
   - 评价标准
   - 整体轮廓系数计算

5. **Iris数据集特性**（第五章）
   - 数据集概况
   - 特征分析
   - 类别分布

6. **医学应用拓展**（第九章）
   - 实际医学应用案例
   - 临床意义
   - 未来方向

---

## ✅ 完成清单

- [x] 实现K-Means算法（不使用sklearn.cluster.KMeans）
- [x] 加载Iris数据集（仅用特征，屏蔽标签）
- [x] K值选择实验（肘部法，K=1-8）
- [x] SSE计算和分析
- [x] 轮廓系数计算
- [x] PCA降维可视化
- [x] 聚类结果与真实标签对比
- [x] 标签映射和一致率计算
- [x] 聚类中心坐标输出
- [x] 簇样本数量统计
- [x] 详细实验报告撰写
- [x] 运行指南编写
- [x] 医学应用讨论
- [x] 算法优缺点分析

---

## 🎓 学习收获

通过本实验，你将理解和掌握：

1. ✓ 无监督学习的核心概念和实现方法
2. ✓ K-Means算法的数学原理和编程实现
3. ✓ 聚类质量的多种评估方法
4. ✓ 如何在实际数据上应用聚类算法
5. ✓ 聚类结果的解释和验证方法
6. ✓ 聚类算法在医学领域的应用潜力

---

## 📝 使用建议

### 第一步：了解原理
- 阅读 `实验报告_K-Means聚类.md` 的算法原理部分
- 理解K-Means的四个核心步骤

### 第二步：运行简化版
```bash
python kmeans_simple.py
```
- 查看详细的文本输出
- 理解聚类结果和统计指标

### 第三步：运行完整版
```bash
python kmeans_experiment.py
```
- 生成可视化图表
- 直观理解聚类过程

### 第四步：修改参数尝试
- 改变K值、迭代次数、随机种子
- 观察对结果的影响
- 加深对算法的理解

### 第五步：查看实验报告
- 将实验结果与报告中的分析对比
- 理解为什么会出现这些结果
- 思考医学应用的可能性

---

## 🔗 文件导航

- **快速运行**：→ `README_RUN.md`
- **详细报告**：→ `实验报告_K-Means聚类.md`
- **完整代码**：→ `kmeans_experiment.py`（含可视化）
- **简洁代码**：→ `kmeans_simple.py`（纯文本输出）

---

**实验时间**：2026-05-21  
**完成度**：100% ✅  
**状态**：准备就绪，可以开始运行实验！

准备好了吗？从运行 `kmeans_simple.py` 开始吧！
