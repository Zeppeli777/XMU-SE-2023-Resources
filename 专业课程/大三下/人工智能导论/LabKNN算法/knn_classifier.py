import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.decomposition import PCA
from collections import Counter
import seaborn as sns

class KNNClassifier:
    """自行实现的K近邻分类器"""

    def __init__(self, k=3, distance_metric='euclidean'):
        """
        初始化KNN分类器

        参数：
            k: K值，选取最近的K个邻居
            distance_metric: 距离度量方式，'euclidean' 或 'manhattan'
        """
        self.k = k
        self.distance_metric = distance_metric
        self.X_train = None
        self.y_train = None

    def fit(self, X_train, y_train):
        """训练模型（存储训练数据）"""
        self.X_train = X_train
        self.y_train = y_train
        return self

    def _calculate_distance(self, sample1, sample2):
        """计算两个样本之间的距离"""
        if self.distance_metric == 'euclidean':
            # 欧氏距离
            return np.sqrt(np.sum((sample1 - sample2) ** 2))
        elif self.distance_metric == 'manhattan':
            # 曼哈顿距离
            return np.sum(np.abs(sample1 - sample2))
        else:
            raise ValueError(f"未知的距离度量方式: {self.distance_metric}")

    def predict(self, X_test):
        """预测测试数据的类别"""
        predictions = []

        for test_sample in X_test:
            # 计算测试样本与所有训练样本的距离
            distances = []
            for train_sample in self.X_train:
                dist = self._calculate_distance(test_sample, train_sample)
                distances.append(dist)

            # 按距离升序排序，获取前K个邻居的索引
            distances = np.array(distances)
            k_nearest_indices = np.argsort(distances)[:self.k]

            # 获取K个邻居的类别标签
            k_nearest_labels = self.y_train[k_nearest_indices]

            # 投票决策：选取出现频率最高的类别
            most_common = Counter(k_nearest_labels).most_common(1)
            prediction = most_common[0][0]
            predictions.append(prediction)

        return np.array(predictions)

    def score(self, X_test, y_test):
        """计算分类准确率"""
        predictions = self.predict(X_test)
        accuracy = np.mean(predictions == y_test)
        return accuracy, predictions


def calculate_confusion_matrix(y_true, y_pred, num_classes=3):
    """计算混淆矩阵"""
    confusion_matrix = np.zeros((num_classes, num_classes))

    for i in range(len(y_true)):
        confusion_matrix[y_true[i]][y_pred[i]] += 1

    return confusion_matrix


def main():
    # ========== 1. Dataset Loading ==========
    print("=" * 60)
    print("Step 1: Load Iris Dataset")
    print("=" * 60)

    iris = load_iris()
    X = iris.data
    y = iris.target

    print("Dataset Info:")
    print(f"  Total Samples: {X.shape[0]}")
    print(f"  Features: {X.shape[1]}")
    print(f"  Classes: {len(np.unique(y))}")
    print(f"  Feature Names: {iris.feature_names}")
    print(f"  Target Names: {iris.target_names}")

    # ========== 2. Data Splitting ==========
    print("\n" + "=" * 60)
    print("Step 2: Split Dataset")
    print("=" * 60)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.5, random_state=42, stratify=y
    )

    print(f"Train Samples: {X_train.shape[0]}")
    print(f"Test Samples: {X_test.shape[0]}")

    # ========== 3. K Selection ==========
    print("\n" + "=" * 60)
    print("Step 3: K Selection Experiment")
    print("=" * 60)

    k_values = [1, 3, 5, 7, 9, 11, 15, 20]
    accuracies = []

    print("\nAccuracy for different K values:")
    print(f"{'K':<5} {'Accuracy':<10}")
    print("-" * 15)

    for k in k_values:
        knn = KNNClassifier(k=k, distance_metric='euclidean')
        knn.fit(X_train, y_train)
        accuracy, _ = knn.score(X_test, y_test)
        accuracies.append(accuracy)
        print(f"{k:<5} {accuracy:.4f}")

    # Find best K
    best_k_idx = np.argmax(accuracies)
    best_k = k_values[best_k_idx]
    best_accuracy = accuracies[best_k_idx]

    print(f"\nBest K: {best_k}, Accuracy: {best_accuracy:.4f}")

    # ========== 4. Best Model Evaluation ==========
    print("\n" + "=" * 60)
    print(f"Step 4: Best Model Evaluation (K={best_k})")
    print("=" * 60)

    best_knn = KNNClassifier(k=best_k, distance_metric='euclidean')
    best_knn.fit(X_train, y_train)
    accuracy, predictions = best_knn.score(X_test, y_test)

    print(f"\nAccuracy: {accuracy:.4f}")

    # Confusion Matrix
    cm = calculate_confusion_matrix(y_test, predictions)
    print("\nConfusion Matrix:")
    print("     Predicted")
    print("     Setosa Versicolour Virginica")
    for i, class_name in enumerate(['Setosa', 'Versicolour', 'Virginica']):
        print(f"{class_name:<12} {cm[i]}")

    # Calculate Precision, Recall, F1 for each class
    print("\nClassification Metrics by Class:")
    print(f"{'Class':<15} {'Precision':<10} {'Recall':<10} {'F1-Score':<10}")
    print("-" * 45)

    for i in range(3):
        tp = cm[i][i]
        fp = np.sum(cm[:, i]) - tp
        fn = np.sum(cm[i, :]) - tp

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        print(f"{iris.target_names[i]:<15} {precision:.4f}     {recall:.4f}     {f1:.4f}")

    # ========== 5. Distance Metric Comparison ==========
    print("\n" + "=" * 60)
    print("Step 5: Distance Metric Comparison (Manhattan vs Euclidean)")
    print("=" * 60)

    knn_euclidean = KNNClassifier(k=best_k, distance_metric='euclidean')
    knn_euclidean.fit(X_train, y_train)
    accuracy_euclidean, _ = knn_euclidean.score(X_test, y_test)

    knn_manhattan = KNNClassifier(k=best_k, distance_metric='manhattan')
    knn_manhattan.fit(X_train, y_train)
    accuracy_manhattan, _ = knn_manhattan.score(X_test, y_test)

    print(f"Euclidean Accuracy: {accuracy_euclidean:.4f}")  # 欧氏距离准确率
    print(f"Manhattan Accuracy: {accuracy_manhattan:.4f}")  # 曼哈顿距离准确率

    # ========== 6. Visualization ==========
    print("\n" + "=" * 60)
    print("Step 6: Visualization")
    print("=" * 60)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('KNN Classification Results', fontsize=16, fontweight='bold')  # KNN算法分类结果分析

    # 6.1 K值vs准确率
    ax1 = axes[0, 0]
    ax1.plot(k_values, accuracies, 'b-o', linewidth=2, markersize=8)
    ax1.axvline(best_k, color='r', linestyle='--', label=f'Best K={best_k}')
    ax1.set_xlabel('K Value', fontsize=12)
    ax1.set_ylabel('Accuracy', fontsize=12)
    ax1.set_title('Effect of K on Accuracy', fontsize=12)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    ax1.set_xticks(k_values)

    # 6.2 Confusion Matrix Heatmap
    ax2 = axes[0, 1]
    sns.heatmap(cm, annot=True, fmt='.0f', cmap='Blues', ax=ax2,
                xticklabels=iris.target_names, yticklabels=iris.target_names)
    ax2.set_title(f'Confusion Matrix (K={best_k})', fontsize=12)
    ax2.set_ylabel('True Label', fontsize=11)
    ax2.set_xlabel('Predicted Label', fontsize=11)

    # 6.3 PCA Visualization (reduce 4 features to 2D)
    ax3 = axes[1, 0]
    pca = PCA(n_components=2)
    X_test_pca = pca.fit_transform(X_test)
    X_train_pca = pca.transform(X_train)

    colors = ['red', 'green', 'blue']
    for i in range(3):
        mask_test = y_test == i
        ax3.scatter(X_test_pca[mask_test, 0], X_test_pca[mask_test, 1],
                   c=colors[i], label=iris.target_names[i], s=100, alpha=0.7, marker='o')

    ax3.set_xlabel(f'PC1 ({pca.explained_variance_ratio_[0]:.2%} variance)', fontsize=11)
    ax3.set_ylabel(f'PC2 ({pca.explained_variance_ratio_[1]:.2%} variance)', fontsize=11)
    ax3.set_title('PCA Visualization - Test Set Distribution', fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # 6.4 Feature Distribution
    ax4 = axes[1, 1]
    feature_importance = np.std(X, axis=0)
    ax4.bar(range(len(iris.feature_names)), feature_importance, color='steelblue')
    ax4.set_xticks(range(len(iris.feature_names)))
    ax4.set_xticklabels([name.split()[0] for name in iris.feature_names], rotation=45)
    ax4.set_ylabel('Standard Deviation', fontsize=11)
    ax4.set_title('Feature Standard Deviations (Importance Reference)', fontsize=12)
    ax4.grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    plt.savefig('knn_results.png', dpi=300, bbox_inches='tight')
    print("✓ Visualization saved as knn_results.png")
    plt.show()

    # ========== 7. Sample Output ==========
    print("\n" + "=" * 60)
    print("Step 7: First 10 Test Samples Predictions")
    print("=" * 60)

    sample_predictions = best_knn.predict(X_test[:10])
    print(f"\n{'Index':<5} {'True Class':<15} {'Predicted':<15} {'Correct':<8}")
    print("-" * 45)

    for i in range(10):
        true_class = iris.target_names[y_test[i]]
        pred_class = iris.target_names[sample_predictions[i]]
        is_correct = "✓" if y_test[i] == sample_predictions[i] else "✗"
        print(f"{i:<5} {true_class:<15} {pred_class:<15} {is_correct:<8}")

    print("\n" + "=" * 60)
    print("Experiment Completed!")
    print("=" * 60)


if __name__ == '__main__':
    main()
