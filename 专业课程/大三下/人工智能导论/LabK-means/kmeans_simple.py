"""
K-Means聚类算法简化版本 - 无需matplotlib也能运行
"""
import numpy as np
from sklearn.datasets import load_iris
from sklearn.decomposition import PCA


class KMeansSimple:
    """K-Means聚类算法实现（简化版）"""

    def __init__(self, k=3, max_iter=300, random_state=42, tol=1e-4):
        self.k = k
        self.max_iter = max_iter
        self.random_state = random_state
        self.tol = tol
        self.centers = None
        self.labels = None

    def fit(self, X):
        """训练K-Means模型"""
        np.random.seed(self.random_state)
        n_samples, n_features = X.shape

        # 初始化：随机选择K个点作为初始聚类中心
        initial_indices = np.random.choice(n_samples, self.k, replace=False)
        self.centers = X[initial_indices].copy()

        for iteration in range(self.max_iter):
            old_centers = self.centers.copy()

            # 分配步骤
            distances = np.zeros((n_samples, self.k))
            for i in range(self.k):
                distances[:, i] = np.linalg.norm(X - self.centers[i], axis=1)

            self.labels = np.argmin(distances, axis=1)

            # 更新步骤
            for i in range(self.k):
                cluster_points = X[self.labels == i]
                if len(cluster_points) > 0:
                    self.centers[i] = cluster_points.mean(axis=0)

            # 检查收敛
            center_shift = np.linalg.norm(self.centers - old_centers)
            if center_shift < self.tol:
                print(f"K={self.k}: 在第{iteration+1}次迭代后收敛")
                break

        return self

    def get_sse(self, X):
        """计算SSE值"""
        sse = 0
        for i in range(self.k):
            cluster_points = X[self.labels == i]
            if len(cluster_points) > 0:
                sse += np.sum((cluster_points - self.centers[i])**2)
        return sse


def map_labels_to_true_labels(predicted_labels, true_labels):
    """将预测标签映射到真实标签"""
    label_mapping = {}
    for pred_label in np.unique(predicted_labels):
        mask = predicted_labels == pred_label
        true_labels_in_cluster = true_labels[mask]
        most_common_true_label = np.bincount(true_labels_in_cluster).argmax()
        label_mapping[pred_label] = most_common_true_label

    mapped_labels = np.array([label_mapping[label] for label in predicted_labels])
    return mapped_labels


def main():
    # 加载数据集
    print("="*70)
    print("K-Means聚类算法实验 - 简化版（仅需numpy和scikit-learn）")
    print("="*70)

    iris = load_iris()
    X = iris.data
    true_labels = iris.target

    print(f"\n1. 数据集信息：")
    print(f"   样本数量: {X.shape[0]}")
    print(f"   特征维度: {X.shape[1]}")
    print(f"   类别数: {len(np.unique(true_labels))}")
    print(f"   特征: 花萼长度、花萼宽度、花瓣长度、花瓣宽度")

    # K值选择（肘部法）
    print(f"\n2. 肘部法 - 选择最优K值：")
    print(f"   {'K值':<5} {'SSE值':<15} {'SSE下降量':<15}")
    print(f"   {'-'*5} {'-'*15} {'-'*15}")

    k_values = [1, 2, 3, 4, 5, 6, 7, 8]
    sse_values = []
    prev_sse = None

    for k in k_values:
        kmeans = KMeansSimple(k=k, max_iter=300, random_state=42)
        kmeans.fit(X)
        sse = kmeans.get_sse(X)
        sse_values.append(sse)

        if prev_sse is None:
            decrease = "-"
            print(f"   {k:<5} {sse:<15.2f} {str(decrease):<15}")
        else:
            decrease = prev_sse - sse
            decrease_rate = (decrease / prev_sse) * 100 if prev_sse > 0 else 0
            print(f"   {k:<5} {sse:<15.2f} {decrease:<15.2f} ({decrease_rate:.1f}%)")

        prev_sse = sse

    # K=3进行详细分析
    print(f"\n3. 使用K=3进行详细分析：")
    kmeans_final = KMeansSimple(k=3, max_iter=300, random_state=42)
    kmeans_final.fit(X)
    final_sse = kmeans_final.get_sse(X)

    # 聚类结果统计
    print(f"\n4. 聚类结果统计：")
    print(f"   最终SSE值: {final_sse:.4f}")
    for i in range(3):
        cluster_size = np.sum(kmeans_final.labels == i)
        print(f"   簇{i}的样本数: {cluster_size}")

    # 聚类中心
    print(f"\n5. 聚类中心坐标：")
    feature_names = ['花萼长度', '花萼宽度', '花瓣长度', '花瓣宽度']
    for i, center in enumerate(kmeans_final.centers):
        print(f"\n   簇{i}的中心:")
        for j, (name, value) in enumerate(zip(feature_names, center)):
            print(f"      {name}: {value:.4f}")

    # 与真实标签对比
    print(f"\n6. 与真实标签的对比分析：")
    mapped_labels = map_labels_to_true_labels(kmeans_final.labels, true_labels)
    consistency_rate = np.mean(mapped_labels == true_labels)

    print(f"   一致率: {consistency_rate*100:.2f}%")
    print(f"   正确分类样本数: {np.sum(mapped_labels == true_labels)}/150")

    # 详细的分类混淆信息
    print(f"\n7. 聚类与真实标签的对应关系：")
    iris_classes = ['Setosa', 'Versicolor', 'Virginica']

    for pred_cluster in range(3):
        mask = kmeans_final.labels == pred_cluster
        cluster_data = true_labels[mask]

        print(f"\n   预测簇{pred_cluster}（{np.sum(mask)}个样本）:")
        for true_class in range(3):
            count = np.sum(cluster_data == true_class)
            if count > 0:
                percentage = (count / np.sum(mask)) * 100
                print(f"      - {iris_classes[true_class]}: {count}个 ({percentage:.1f}%)")

    # 特征重要性分析
    print(f"\n8. 特征分析（各簇中心的特征值）:")
    print(f"\n   {'特征':<12} {'簇0':<12} {'簇1':<12} {'簇2':<12}")
    print(f"   {'-'*12} {'-'*12} {'-'*12} {'-'*12}")

    for j, name in enumerate(feature_names):
        values = " ".join([f"{kmeans_final.centers[i, j]:<12.2f}" for i in range(3)])
        print(f"   {name:<12} {values}")

    # PCA分析
    print(f"\n9. 主成分分析（PCA）:")
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X)

    print(f"   第1主成分解释方差比: {pca.explained_variance_ratio_[0]*100:.2f}%")
    print(f"   第2主成分解释方差比: {pca.explained_variance_ratio_[1]*100:.2f}%")
    print(f"   总方差解释比: {(pca.explained_variance_ratio_[0]+pca.explained_variance_ratio_[1])*100:.2f}%")

    # 总结
    print(f"\n" + "="*70)
    print("实验总结")
    print("="*70)
    print(f"""
    • K值选择：通过肘部法，K=3为最优选择
    • 聚类效果：与真实标签一致率为 {consistency_rate*100:.2f}%
    • 收敛性：算法在有限迭代内收敛
    • 可分性：花瓣特征提供最强的区分能力

    关键发现：
    - Setosa与其他两种鸢尾花分离明显
    - Versicolor和Virginica在某些特征上有重叠
    - K-Means能有效捕捉数据中的自然聚类结构
    """)

    print(f"实验完成！")
    return kmeans_final, X, true_labels


if __name__ == "__main__":
    kmeans_model, X_data, true_labels_data = main()
