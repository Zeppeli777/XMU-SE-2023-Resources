# 实验二：KNN算法实现详解

## 环境要求
- Python 3.7+
- 必需库：numpy, scikit-learn, matplotlib, seaborn

### 安装命令
```bash
pip install numpy scikit-learn matplotlib seaborn
```

## 文件说明

- **knn_classifier.py** - 完整的KNN算法实现和实验代码

## 运行方式

### 方法1：在Python IDE中运行
直接运行 `knn_classifier.py` 文件即可

### 方法2：命令行运行
```bash
python knn_classifier.py
或
python3 knn_classifier.py
```

## 代码核心模块说明

### 1. KNNClassifier 类

#### 初始化方法 (`__init__`)
- 参数说明：
  - `k`: K值，默认为3
  - `distance_metric`: 距离度量方式（'euclidean' 或 'manhattan'）

#### fit() 方法
- 功能：存储训练数据（懒惰学习特点）
- 参数：X_train（训练特征），y_train（训练标签）

#### predict() 方法
- 功能：对测试数据进行分类预测
- 步骤：
  1. 计算测试样本与所有训练样本的距离
  2. 按距离升序排序，取前K个最近邻
  3. 统计K个邻居的类别频率
  4. 返回频率最高的类别

#### score() 方法
- 功能：计算分类准确率
- 返回：(准确率, 预测结果)

### 2. 距离计算方法

#### 欧氏距离 (Euclidean Distance)
$$d = \sqrt{\sum_{i=1}^{n}(x_i - y_i)^2}$$

#### 曼哈顿距离 (Manhattan Distance)
$$d = \sum_{i=1}^{n}|x_i - y_i|$$

### 3. 混淆矩阵计算
函数 `calculate_confusion_matrix()` 计算分类结果：
- 行表示真实类别
- 列表示预测类别
- 对角线元素为正确分类的样本数

## 实验步骤详解

### Step 1: 数据集加载
加载Iris数据集，包含150个样本，4个特征，3个类别

### Step 2: 数据划分
使用50%分割（75训练样本，75测试样本）
- 保证训练集和测试集无重叠
- 使用stratify参数保持各类别比例

### Step 3: K值选择实验
测试K值：[1, 3, 5, 7, 9, 11, 15, 20]
- 找出最佳K值
- 分析奇偶性影响

### Step 4: 详细评估
计算最佳模型的：
- 分类准确率
- 混淆矩阵
- 各类别的精确率、召回率、F1值

### Step 5: 距离度量对比
比较欧氏距离和曼哈顿距离的性能

### Step 6: 可视化
生成4个图表：
1. K值vs准确率曲线
2. 混淆矩阵热力图
3. PCA二维降维可视化
4. 特征标准差分布

### Step 7: 样本预测结果
展示前10个测试样本的预测结果

## 关键知识点

### 为什么K值通常选奇数？
- 奇数K值避免投票平局
- 例如K=2时，可能出现各有1票的情况
- K=3时，必定有一个类别票数最多

### 懒惰学习 (Lazy Learning)
- 训练阶段只是存储数据
- 预测时才进行计算
- 优点：能自适应数据变化
- 缺点：预测较慢，内存需求大

### K值选择的影响
- **K过小**（如K=1）：
  - 容易过拟合
  - 易受噪声影响
  - 决策边界复杂
  
- **K过大**（如K=n）：
  - 容易欠拟合
  - 决策边界过于平滑
  - 类别分化不清

## 输出解释

### 混淆矩阵
```
     预测类别
     Setosa Versicolour Virginica
Setosa     [数值]     [数值]      [数值]
Versicolour [数值]    [数值]      [数值]
Virginica   [数值]    [数值]      [数值]
```

### 性能指标
- **精确率 (Precision)**: TP / (TP + FP) - 预测正确率
- **召回率 (Recall)**: TP / (TP + FN) - 查找正确率
- **F1值**: 2×精确率×召回率 / (精确率 + 召回率)

## 常见问题

**Q: 代码运行时出错怎么办？**
A: 检查是否安装了所有依赖库，运行 `pip install -r requirements.txt` 或单独安装各库

**Q: 如何修改K值？**
A: 在 `k_values = [1, 3, 5, 7, 9, 11, 15, 20]` 行修改列表

**Q: 如何使用不同的训练集/测试集比例？**
A: 修改 `train_test_split()` 中的 `test_size` 参数
