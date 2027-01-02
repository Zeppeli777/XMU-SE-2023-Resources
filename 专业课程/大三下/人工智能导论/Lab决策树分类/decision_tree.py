"""
决策树分类实验 - ID3算法实现
"""
import numpy as np
import pandas as pd
from collections import Counter
import math
from ucimlrepo import fetch_ucirepo
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import KBinsDiscretizer
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


class DecisionTreeID3:
    """ID3决策树分类器 - 自行实现"""

    def __init__(self, max_depth=None, min_samples_split=2):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.tree = None
        self.feature_names = None
        self.class_names = None

    def _entropy(self, y):
        """计算信息熵 H(D) = -sum(p_k * log2(p_k))"""
        if len(y) == 0:
            return 0
        value_counts = Counter(y)
        entropy = 0
        for count in value_counts.values():
            p = count / len(y)
            if p > 0:
                entropy -= p * math.log2(p)
        return entropy

    def _conditional_entropy(self, y, feature_values):
        """计算条件熵 H(D|A)"""
        n = len(y)
        feature_counts = Counter(feature_values)
        conditional_entropy = 0

        for feature_value in feature_counts:
            mask = feature_values == feature_value
            subset_y = y[mask]
            weight = len(subset_y) / n
            conditional_entropy += weight * self._entropy(subset_y)

        return conditional_entropy

    def _information_gain(self, y, feature_values):
        """计算信息增益 Gain(D, A) = H(D) - H(D|A)"""
        h_d = self._entropy(y)
        h_d_a = self._conditional_entropy(y, feature_values)
        return h_d - h_d_a

    def _select_best_feature(self, X, y):
        """选择信息增益最大的特征"""
        best_gain = -1
        best_feature_idx = -1

        for feature_idx in range(X.shape[1]):
            feature_values = X[:, feature_idx]
            gain = self._information_gain(y, feature_values)

            if gain > best_gain:
                best_gain = gain
                best_feature_idx = feature_idx

        return best_feature_idx, best_gain

    def _build_tree(self, X, y, depth=0, feature_indices=None):
        """递归构建决策树"""
        if feature_indices is None:
            feature_indices = list(range(X.shape[1]))

        # 停止条件1：所有样本属于同一类别
        if len(np.unique(y)) == 1:
            return {'type': 'leaf', 'class': y[0]}

        # 停止条件2：无剩余特征可划分
        if len(feature_indices) == 0:
            most_common_class = Counter(y).most_common(1)[0][0]
            return {'type': 'leaf', 'class': most_common_class}

        # 停止条件3：达到最大深度
        if self.max_depth is not None and depth >= self.max_depth:
            most_common_class = Counter(y).most_common(1)[0][0]
            return {'type': 'leaf', 'class': most_common_class}

        # 停止条件4：样本数小于最小分割数
        if len(y) < self.min_samples_split:
            most_common_class = Counter(y).most_common(1)[0][0]
            return {'type': 'leaf', 'class': most_common_class}

        # 选择最优划分特征
        best_feature_idx, best_gain = self._select_best_feature(X[:, feature_indices], y)

        if best_feature_idx == -1:
            most_common_class = Counter(y).most_common(1)[0][0]
            return {'type': 'leaf', 'class': most_common_class}

        actual_feature_idx = feature_indices[best_feature_idx]
        feature_values = X[:, actual_feature_idx]
        unique_values = np.unique(feature_values)

        node = {
            'type': 'internal',
            'feature': actual_feature_idx,
            'feature_name': self.feature_names[actual_feature_idx] if self.feature_names else f'Feature {actual_feature_idx}',
            'children': {},
            'gain': best_gain
        }

        # 递归构建子树
        for value in unique_values:
            mask = feature_values == value
            subset_X = X[mask]
            subset_y = y[mask]

            node['children'][value] = self._build_tree(
                subset_X, subset_y, depth + 1, feature_indices
            )

        return node

    def fit(self, X, y, feature_names=None, class_names=None):
        """训练决策树"""
        self.feature_names = feature_names
        self.class_names = class_names
        self.tree = self._build_tree(X, y)
        return self

    def _predict_sample(self, sample, node):
        """预测单个样本"""
        if node['type'] == 'leaf':
            return node['class']

        feature_idx = node['feature']
        feature_value = sample[feature_idx]

        if feature_value in node['children']:
            return self._predict_sample(sample, node['children'][feature_value])
        else:
            # 如果特征值不在子树中，返回最常见的子节点
            leaf_classes = []
            def collect_leaf_classes(n):
                if n['type'] == 'leaf':
                    leaf_classes.append(n['class'])
                else:
                    for child in n['children'].values():
                        collect_leaf_classes(child)
            collect_leaf_classes(node)
            if leaf_classes:
                return Counter(leaf_classes).most_common(1)[0][0]
            return 0

    def predict(self, X):
        """预测"""
        predictions = []
        for sample in X:
            predictions.append(self._predict_sample(sample, self.tree))
        return np.array(predictions)

    def _print_tree(self, node, depth=0, prefix=""):
        """打印树的文本结构"""
        indent = "  " * depth
        if node['type'] == 'leaf':
            print(f"{indent}{prefix}Class: {node['class']}")
        else:
            feature_name = node['feature_name']
            print(f"{indent}{prefix}{feature_name} (Gain: {node['gain']:.4f})")
            for value, child in sorted(node['children'].items()):
                print(f"{indent}  ├─ {feature_name} = {value:.2f}:")
                self._print_tree(child, depth + 2, "")

    def print_tree(self):
        """打印决策树"""
        print("决策树结构:")
        if self.tree:
            self._print_tree(self.tree)


def discretize_features(X, n_bins=3):
    """连续特征离散化 - 按分位数分为"低、中、高"三个区间"""
    discretizer = KBinsDiscretizer(n_bins=n_bins, encode='ordinal', strategy='quantile')
    X_discrete = discretizer.fit_transform(X)
    return X_discrete.astype(int)


def load_and_prepare_data():
    """加载和准备Iris数据集"""
    iris = fetch_ucirepo(id=53)
    X = iris.data.features.to_numpy()
    y = iris.data.targets.to_numpy().ravel()

    # 将字符串标签映射为整数
    label_map = {'Iris-setosa': 0, 'Iris-versicolor': 1, 'Iris-virginica': 2}
    y = np.array([label_map[label] for label in y])

    # 离散化连续特征
    X_discrete = discretize_features(X, n_bins=3)

    # 分割训练集和测试集（75% 训练，25% 测试）
    X_train, X_test, y_train, y_test = train_test_split(
        X_discrete, y, test_size=0.25, random_state=42, stratify=y
    )

    feature_names = list(iris.data.features.columns)
    class_names = ['Iris-setosa', 'Iris-versicolor', 'Iris-virginica']

    return X_train, X_test, y_train, y_test, feature_names, class_names, X


def main():
    print("=" * 70)
    print("决策树分类实验 - ID3算法与CART算法对比")
    print("=" * 70)

    # 1. 数据准备
    print("\n[1] 数据集准备")
    print("-" * 70)
    X_train, X_test, y_train, y_test, feature_names, class_names, X_original = load_and_prepare_data()
    print(f"[OK] 使用Iris鸢尾花数据集")
    print(f"  - 总样本数: 150")
    print(f"  - 特征数: 4 (萼片长度、萼片宽度、花瓣长度、花瓣宽度)")
    print(f"  - 类别数: 3 ({', '.join(class_names)})")
    print(f"  - 训练集大小: {len(X_train)}")
    print(f"  - 测试集大小: {len(X_test)}")
    print(f"  - 特征离散化: 按分位数分为3个区间(低、中、高)")

    # 2. ID3算法实现和训练
    print("\n[2] ID3决策树算法实现和训练")
    print("-" * 70)

    dt_id3 = DecisionTreeID3(max_depth=5, min_samples_split=2)
    dt_id3.fit(X_train, y_train, feature_names=feature_names, class_names=class_names)

    y_pred_id3 = dt_id3.predict(X_test)
    accuracy_id3 = accuracy_score(y_test, y_pred_id3)

    print(f"[OK] ID3决策树训练完成")
    print(f"  - 最大深度限制: 5")
    print(f"  - 最小分割样本数: 2")
    print(f"\nID3算法决策树结构:")
    dt_id3.print_tree()

    # 3. CART算法（sklearn实现）
    print("\n[3] CART决策树算法（sklearn）训练")
    print("-" * 70)

    dt_cart = DecisionTreeClassifier(max_depth=5, min_samples_split=2, random_state=42)
    dt_cart.fit(X_train, y_train)

    y_pred_cart = dt_cart.predict(X_test)
    accuracy_cart = accuracy_score(y_test, y_pred_cart)

    print(f"[OK] CART决策树训练完成")
    print(f"  - 最大深度限制: 5")
    print(f"  - 最小分割样本数: 2")
    print(f"  - 特征重要性: {dict(zip(feature_names, dt_cart.feature_importances_))}")

    # 4. 分类结果评估
    print("\n[4] 分类结果评估")
    print("-" * 70)

    print("\nID3算法性能:")
    print(f"  分类准确率: {accuracy_id3:.4f} ({int(accuracy_id3 * len(y_test))}/{len(y_test)})")
    print("\n分类报告:")
    print(classification_report(y_test, y_pred_id3, target_names=class_names))

    print("\nCART算法性能:")
    print(f"  分类准确率: {accuracy_cart:.4f} ({int(accuracy_cart * len(y_test))}/{len(y_test)})")
    print("\n分类报告:")
    print(classification_report(y_test, y_pred_cart, target_names=class_names))

    # 5. 详细分析
    print("\n[5] 详细分析")
    print("-" * 70)

    print("\n混淆矩阵 (ID3):")
    cm_id3 = confusion_matrix(y_test, y_pred_id3)
    print(cm_id3)

    print("\n混淆矩阵 (CART):")
    cm_cart = confusion_matrix(y_test, y_pred_cart)
    print(cm_cart)

    # 6. 信息增益计算示例
    print("\n[6] 信息增益计算示例")
    print("-" * 70)
    print("在根节点处，计算每个特征的信息增益：")

    dt_calc = DecisionTreeID3()
    for idx, feature_name in enumerate(feature_names):
        gain = dt_calc._information_gain(y_train, X_train[:, idx])
        print(f"  {feature_name}: {gain:.4f}")

    # 7. 保存结果
    print("\n[7] 生成可视化结果")
    print("-" * 70)

    # 可视化CART决策树
    fig, ax = plt.subplots(figsize=(20, 10))
    plot_tree(dt_cart, feature_names=feature_names, class_names=class_names,
              filled=True, ax=ax, rounded=True, fontsize=10)
    plt.title('CART决策树结构可视化', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('decision_tree_visualization.png', dpi=150, bbox_inches='tight')
    print(f"[OK] 决策树可视化已保存: decision_tree_visualization.png")

    # 混淆矩阵可视化
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    sns.heatmap(cm_id3, annot=True, fmt='d', cmap='Blues', xticklabels=class_names,
                yticklabels=class_names, ax=axes[0])
    axes[0].set_title(f'ID3混淆矩阵 (准确率: {accuracy_id3:.2%})', fontweight='bold')
    axes[0].set_ylabel('真实标签')
    axes[0].set_xlabel('预测标签')

    sns.heatmap(cm_cart, annot=True, fmt='d', cmap='Greens', xticklabels=class_names,
                yticklabels=class_names, ax=axes[1])
    axes[1].set_title(f'CART混淆矩阵 (准确率: {accuracy_cart:.2%})', fontweight='bold')
    axes[1].set_ylabel('真实标签')
    axes[1].set_xlabel('预测标签')

    plt.tight_layout()
    plt.savefig('confusion_matrices.png', dpi=150, bbox_inches='tight')
    print(f"[OK] 混淆矩阵已保存: confusion_matrices.png")

    # 特征重要性可视化
    fig, ax = plt.subplots(figsize=(10, 6))
    indices = np.argsort(dt_cart.feature_importances_)[::-1]
    importances = dt_cart.feature_importances_[indices]
    feature_names_sorted = [feature_names[i] for i in indices]

    ax.bar(range(len(importances)), importances)
    ax.set_xticks(range(len(importances)))
    ax.set_xticklabels(feature_names_sorted, rotation=45, ha='right')
    ax.set_ylabel('重要性')
    ax.set_title('CART决策树特征重要性', fontweight='bold')
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=150, bbox_inches='tight')
    print(f"[OK] 特征重要性已保存: feature_importance.png")

    # 测试集预测结果详细输出
    print("\n[8] 测试集预测详细结果（前20个样本）")
    print("-" * 70)
    print(f"{'样本':<6} {'真实':<10} {'ID3预测':<10} {'CART预测':<10}")
    print("-" * 70)
    for i in range(min(20, len(y_test))):
        real_class = class_names[y_test[i]]
        pred_id3 = class_names[y_pred_id3[i]]
        pred_cart = class_names[y_pred_cart[i]]
        print(f"{i+1:<6} {real_class:<10} {pred_id3:<10} {pred_cart:<10}")

    print("\n" + "=" * 70)
    print("实验完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
