import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from collections import Counter

class KNNClassifier:
    """自行实现的K近邻分类器"""

    def __init__(self, k=3, distance_metric='euclidean'):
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
            return np.sqrt(np.sum((sample1 - sample2) ** 2))
        elif self.distance_metric == 'manhattan':
            return np.sum(np.abs(sample1 - sample2))
        else:
            raise ValueError(f"未知的距离度量方式: {self.distance_metric}")

    def predict(self, X_test):
        """预测测试数据的类别"""
        predictions = []
        for test_sample in X_test:
            distances = []
            for train_sample in self.X_train:
                dist = self._calculate_distance(test_sample, train_sample)
                distances.append(dist)
            distances = np.array(distances)
            k_nearest_indices = np.argsort(distances)[:self.k]
            k_nearest_labels = self.y_train[k_nearest_indices]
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
    # ========== 1. 数据集加载 ==========
    print("=" * 70)
    print("第1步：加载Iris数据集")
    print("=" * 70)

    iris = load_iris()
    X = iris.data
    y = iris.target

    print(f"数据集信息：")
    print(f"  总样本数：{X.shape[0]}")
    print(f"  特征数：{X.shape[1]}")
    print(f"  类别数：{len(np.unique(y))}")
    print(f"  特征名称：{iris.feature_names}")
    print(f"  类别名称：{iris.target_names}")

    # ========== 2. 数据划分 ==========
    print("\n" + "=" * 70)
    print("第2步：数据集划分")
    print("=" * 70)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.5, random_state=42, stratify=y
    )

    print(f"训练集样本数：{X_train.shape[0]}")
    print(f"测试集样本数：{X_test.shape[0]}")
    print(f"\n各类别在训练集中的分布：")
    for i, class_name in enumerate(iris.target_names):
        count = np.sum(y_train == i)
        print(f"  {class_name}: {count}")
    print(f"\n各类别在测试集中的分布：")
    for i, class_name in enumerate(iris.target_names):
        count = np.sum(y_test == i)
        print(f"  {class_name}: {count}")

    # ========== 3. K值选择实验 ==========
    print("\n" + "=" * 70)
    print("第3步：K值选择实验")
    print("=" * 70)

    k_values = [1, 3, 5, 7, 9, 11, 15, 20]
    accuracies = []

    print("\n测试不同K值的分类准确率：")
    print(f"{'K值':<6} {'准确率':<10} {'错误数':<10}")
    print("-" * 26)

    for k in k_values:
        knn = KNNClassifier(k=k, distance_metric='euclidean')
        knn.fit(X_train, y_train)
        accuracy, predictions = knn.score(X_test, y_test)
        accuracies.append(accuracy)
        errors = np.sum(predictions != y_test)
        print(f"{k:<6} {accuracy:.4f}     {errors:<10}")

    best_k_idx = np.argmax(accuracies)
    best_k = k_values[best_k_idx]
    best_accuracy = accuracies[best_k_idx]

    print(f"\n{'*'*70}")
    print(f"最佳K值：{best_k}，对应准确率：{best_accuracy:.4f}")
    print(f"{'*'*70}")

    # ========== 4. 最佳模型详细评估 ==========
    print("\n" + "=" * 70)
    print(f"第4步：最佳模型详细评估（K={best_k}）")
    print("=" * 70)

    best_knn = KNNClassifier(k=best_k, distance_metric='euclidean')
    best_knn.fit(X_train, y_train)
    accuracy, predictions = best_knn.score(X_test, y_test)

    print(f"\n分类准确率：{accuracy:.4f} ({np.sum(predictions == y_test)}/{len(y_test)})")

    # 混淆矩阵
    cm = calculate_confusion_matrix(y_test, predictions)
    print("\n混淆矩阵：")
    print("             Setosa  Versicolour  Virginica")
    for i, class_name in enumerate(iris.target_names):
        row = [int(cm[i][j]) for j in range(3)]
        print(f"{class_name:<15} {row[0]:<11} {row[1]:<12} {row[2]}")

    # 各类别性能指标
    print("\n各类别的分类性能指标：")
    print(f"{'类别':<15} {'精确率':<12} {'召回率':<12} {'F1值':<10}")
    print("-" * 51)

    for i in range(3):
        tp = cm[i][i]
        fp = np.sum(cm[:, i]) - tp
        fn = np.sum(cm[i, :]) - tp

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        print(f"{iris.target_names[i]:<15} {precision:.4f}       {recall:.4f}       {f1:.4f}")

    # ========== 5. 距离度量对比 ==========
    print("\n" + "=" * 70)
    print("第5步：距离度量对比")
    print("=" * 70)

    knn_euclidean = KNNClassifier(k=best_k, distance_metric='euclidean')
    knn_euclidean.fit(X_train, y_train)
    accuracy_euclidean, _ = knn_euclidean.score(X_test, y_test)

    knn_manhattan = KNNClassifier(k=best_k, distance_metric='manhattan')
    knn_manhattan.fit(X_train, y_train)
    accuracy_manhattan, _ = knn_manhattan.score(X_test, y_test)

    print(f"\n欧氏距离准确率：{accuracy_euclidean:.4f}")
    print(f"曼哈顿距离准确率：{accuracy_manhattan:.4f}")

    if accuracy_euclidean > accuracy_manhattan:
        print(f"\n✓ 欧氏距离在本数据集上表现更好，提高了 {(accuracy_euclidean - accuracy_manhattan):.4f}")
    else:
        print(f"\n✓ 曼哈顿距离在本数据集上表现更好，提高了 {(accuracy_manhattan - accuracy_euclidean):.4f}")

    # ========== 6. 样本预测结果 ==========
    print("\n" + "=" * 70)
    print("第6步：测试集预测结果展示（前15个样本）")
    print("=" * 70)

    sample_predictions = best_knn.predict(X_test[:15])
    print(f"\n{'索引':<6} {'花萼长度':<10} {'花萼宽度':<10} {'花瓣长度':<10} {'花瓣宽度':<10} {'真实':<15} {'预测':<15} {'结果':<6}")
    print("-" * 95)

    for i in range(15):
        sample = X_test[i]
        true_class = iris.target_names[y_test[i]]
        pred_class = iris.target_names[sample_predictions[i]]
        is_correct = "✓ 正确" if y_test[i] == sample_predictions[i] else "✗ 错误"
        print(f"{i:<6} {sample[0]:<10.2f} {sample[1]:<10.2f} {sample[2]:<10.2f} {sample[3]:<10.2f} {true_class:<15} {pred_class:<15} {is_correct:<6}")

    # ========== 7. K值分析 ==========
    print("\n" + "=" * 70)
    print("第7步：K值分析与讨论")
    print("=" * 70)

    print("""
关键观察：
1. 奇数K值的重要性：
   - K值通常选择奇数以避免投票平局
   - 例如K=2时可能两个邻居各属于不同类别，无法决出
   - K=3时必定有一个类别票数最多

2. K值对模型性能的影响：
   - K较小（如K=1）：模型过拟合，易受噪声影响
   - K中等（如K=5-7）：通常达到最佳性能
   - K较大（如K=20）：决策边界平滑，易欠拟合

3. 最优K值的选择：
   - 最佳K值为 {}（准确率：{:.4f}）
   - 这个K值平衡了模型的偏差和方差
""".format(best_k, best_accuracy))

    # ========== 8. 数据特征分析 ==========
    print("\n" + "=" * 70)
    print("第8步：数据特征分析")
    print("=" * 70)

    print("\n各特征统计信息（训练集）：")
    print(f"{'特征名':<20} {'最小值':<12} {'最大值':<12} {'平均值':<12} {'标准差':<12}")
    print("-" * 60)

    for j, feature_name in enumerate(iris.feature_names):
        print(f"{feature_name:<20} {X_train[:, j].min():<12.3f} {X_train[:, j].max():<12.3f} {X_train[:, j].mean():<12.3f} {X_train[:, j].std():<12.3f}")

    print("\n" + "=" * 70)
    print("✓ 实验完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
