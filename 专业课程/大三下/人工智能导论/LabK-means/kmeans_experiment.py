import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class KMeans:
    """K-Means聚类算法实现"""

    def __init__(self, k=3, max_iter=300, random_state=42, tol=1e-4):
        self.k = k
        self.max_iter = max_iter
        self.random_state = random_state
        self.tol = tol
        self.centers = None
        self.labels = None
        self.sse_history = []

    def fit(self, X):
        """训练K-Means模型"""
        np.random.seed(self.random_state)
        n_samples, n_features = X.shape

        # 初始化：随机选择K个点作为初始聚类中心
        initial_indices = np.random.choice(n_samples, self.k, replace=False)
        self.centers = X[initial_indices].copy()

        for iteration in range(self.max_iter):
            # 保存旧的聚类中心
            old_centers = self.centers.copy()

            # 分配步骤：计算每个样本到各个聚类中心的距离
            distances = np.zeros((n_samples, self.k))
            for i in range(self.k):
                distances[:, i] = np.linalg.norm(X - self.centers[i], axis=1)

            # 将样本分配到距离最近的簇
            self.labels = np.argmin(distances, axis=1)

            # 更新步骤：重新计算每个簇的中心
            for i in range(self.k):
                cluster_points = X[self.labels == i]
                if len(cluster_points) > 0:
                    self.centers[i] = cluster_points.mean(axis=0)

            # 计算SSE
            sse = self._calculate_sse(X)
            self.sse_history.append(sse)

            # 检查收敛条件
            center_shift = np.linalg.norm(self.centers - old_centers)
            if center_shift < self.tol:
                print(f"K={self.k}: 在第{iteration+1}次迭代后收敛")
                break

        return self

    def _calculate_sse(self, X):
        """计算总误差平方和 (Sum of Squared Errors)"""
        sse = 0
        for i in range(self.k):
            cluster_points = X[self.labels == i]
            if len(cluster_points) > 0:
                sse += np.sum((cluster_points - self.centers[i])**2)
        return sse

    def get_sse(self, X):
        """获取最终SSE值"""
        return self._calculate_sse(X)


def calculate_silhouette_coefficient(X, labels):
    """计算轮廓系数"""
    return silhouette_score(X, labels)


def map_labels_to_true_labels(predicted_labels, true_labels):
    """将预测标签映射到真实标签（通过多数表决）"""
    label_mapping = {}

    # 找到每个预测标签对应的真实标签
    for pred_label in np.unique(predicted_labels):
        mask = predicted_labels == pred_label
        true_labels_in_cluster = true_labels[mask]
        # 使用多数表决找到对应的真实标签
        most_common_true_label = np.bincount(true_labels_in_cluster).argmax()
        label_mapping[pred_label] = most_common_true_label

    # 映射预测标签
    mapped_labels = np.array([label_mapping[label] for label in predicted_labels])
    return mapped_labels


def calculate_consistency_rate(predicted_labels, true_labels):
    """计算聚类结果与真实标签的一致率"""
    mapped_labels = map_labels_to_true_labels(predicted_labels, true_labels)
    accuracy = np.mean(mapped_labels == true_labels)
    return accuracy


def main():
    # 1. 加载数据集
    print("="*60)
    print("K-Means聚类算法实验")
    print("="*60)

    iris = load_iris()
    X = iris.data  # 只使用特征，不使用标签
    true_labels = iris.target

    print(f"\n1. 数据集信息：")
    print(f"   - 样本数量: {X.shape[0]}")
    print(f"   - 特征维度: {X.shape[1]}")
    print(f"   - 类别数: {len(np.unique(true_labels))}")
    print(f"   - 特征名称: {iris.feature_names}")

    # 2. K值选择实验（肘部法）
    print(f"\n2. 肘部法实验 - K值选择：")
    k_values = [1, 2, 3, 4, 5, 6, 7, 8]
    sse_values = []

    for k in k_values:
        kmeans = KMeans(k=k, max_iter=300, random_state=42)
        kmeans.fit(X)
        sse = kmeans.get_sse(X)
        sse_values.append(sse)
        print(f"   K={k}: SSE={sse:.4f}")

    # 3. 使用K=3进行主要实验
    print(f"\n3. K=3的K-Means聚类分析：")
    kmeans_final = KMeans(k=3, max_iter=300, random_state=42)
    kmeans_final.fit(X)
    final_sse = kmeans_final.get_sse(X)

    # 4. 聚类结果统计
    print(f"\n4. 聚类结果统计：")
    print(f"   - 最终SSE值: {final_sse:.4f}")

    for i in range(3):
        cluster_size = np.sum(kmeans_final.labels == i)
        print(f"   - 簇{i}的样本数: {cluster_size}")

    # 5. 聚类中心坐标
    print(f"\n5. 聚类中心坐标：")
    feature_names = ['花萼长度', '花萼宽度', '花瓣长度', '花瓣宽度']
    for i, center in enumerate(kmeans_final.centers):
        print(f"   簇{i}的中心: {center}")
        for j, (name, value) in enumerate(zip(feature_names, center)):
            print(f"      {name}: {value:.4f}")

    # 6. 计算轮廓系数
    silhouette_coef = calculate_silhouette_coefficient(X, kmeans_final.labels)
    print(f"\n6. 轮廓系数（K=3）: {silhouette_coef:.4f}")
    print(f"   （范围[-1,1]，越接近1表示聚类效果越好）")

    # 7. 与真实标签对比
    consistency_rate = calculate_consistency_rate(kmeans_final.labels, true_labels)
    print(f"\n7. 与真实标签的一致率: {consistency_rate*100:.2f}%")

    # 8. 可视化
    print(f"\n8. 生成可视化结果...")
    visualize_results(X, kmeans_final.labels, true_labels, sse_values, k_values, kmeans_final)

    print(f"\n实验完成！")


def visualize_results(X, predicted_labels, true_labels, sse_values, k_values, kmeans_model):
    """可视化聚类结果"""

    # PCA降维至2维
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X)

    fig = plt.figure(figsize=(16, 12))

    # 1. SSE随K值变化曲线
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(k_values, sse_values, 'bo-', linewidth=2, markersize=8)
    ax1.set_xlabel('K值', fontsize=11)
    ax1.set_ylabel('SSE', fontsize=11)
    ax1.set_title('肘部法: SSE随K值变化', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.axvline(x=3, color='r', linestyle='--', alpha=0.5, label='最优K=3')
    ax1.legend()

    # 2. K-Means聚类结果（PCA 2D投影）
    ax2 = plt.subplot(2, 3, 2)
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    for i in range(3):
        mask = predicted_labels == i
        ax2.scatter(X_pca[mask, 0], X_pca[mask, 1], c=colors[i],
                   label=f'簇{i}', s=50, alpha=0.7, edgecolors='black', linewidth=0.5)

    # 绘制聚类中心
    centers_pca = pca.transform(kmeans_model.centers)
    ax2.scatter(centers_pca[:, 0], centers_pca[:, 1], c='red', marker='*',
               s=500, edgecolors='black', linewidth=2, label='聚类中心', zorder=5)

    ax2.set_xlabel(f'第1主成分 ({pca.explained_variance_ratio_[0]*100:.1f}%)', fontsize=11)
    ax2.set_ylabel(f'第2主成分 ({pca.explained_variance_ratio_[1]*100:.1f}%)', fontsize=11)
    ax2.set_title('K-Means聚类结果（PCA 2D投影）', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 3. 真实标签（PCA 2D投影）
    ax3 = plt.subplot(2, 3, 3)
    iris_classes = ['Setosa', 'Versicolor', 'Virginica']
    colors_true = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    for i in range(3):
        mask = true_labels == i
        ax3.scatter(X_pca[mask, 0], X_pca[mask, 1], c=colors_true[i],
                   label=iris_classes[i], s=50, alpha=0.7, edgecolors='black', linewidth=0.5)

    ax3.set_xlabel(f'第1主成分 ({pca.explained_variance_ratio_[0]*100:.1f}%)', fontsize=11)
    ax3.set_ylabel(f'第2主成分 ({pca.explained_variance_ratio_[1]*100:.1f}%)', fontsize=11)
    ax3.set_title('真实标签（PCA 2D投影）', fontsize=12, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # 4. 不同特征组合的聚类结果
    ax4 = plt.subplot(2, 3, 4)
    feature_1, feature_2 = 2, 3  # 花瓣长度和花瓣宽度
    for i in range(3):
        mask = predicted_labels == i
        ax4.scatter(X[mask, feature_1], X[mask, feature_2], c=colors[i],
                   label=f'簇{i}', s=50, alpha=0.7, edgecolors='black', linewidth=0.5)

    ax4.scatter(kmeans_model.centers[:, feature_1], kmeans_model.centers[:, feature_2],
               c='red', marker='*', s=500, edgecolors='black', linewidth=2, zorder=5)

    ax4.set_xlabel('花瓣长度', fontsize=11)
    ax4.set_ylabel('花瓣宽度', fontsize=11)
    ax4.set_title('聚类结果（花瓣特征）', fontsize=12, fontweight='bold')
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    # 5. 簇大小分布
    ax5 = plt.subplot(2, 3, 5)
    cluster_sizes = [np.sum(predicted_labels == i) for i in range(3)]
    bars = ax5.bar(range(3), cluster_sizes, color=colors, edgecolor='black', linewidth=1.5)
    ax5.set_xlabel('簇编号', fontsize=11)
    ax5.set_ylabel('样本数量', fontsize=11)
    ax5.set_title('各簇的样本数量分布', fontsize=12, fontweight='bold')
    ax5.set_xticks(range(3))
    for bar, size in zip(bars, cluster_sizes):
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(size)}', ha='center', va='bottom', fontsize=10)
    ax5.grid(True, alpha=0.3, axis='y')

    # 6. 统计信息
    ax6 = plt.subplot(2, 3, 6)
    ax6.axis('off')

    mapped_labels = map_labels_to_true_labels(predicted_labels, true_labels)
    consistency_rate = np.mean(mapped_labels == true_labels)
    silhouette_coef = calculate_silhouette_coefficient(X, predicted_labels)

    stats_text = f"""K-Means聚类统计（K=3）

SSE值: {kmeans_model.get_sse(X):.4f}

轮廓系数: {silhouette_coef:.4f}

与真实标签一致率: {consistency_rate*100:.2f}%

方差解释率（2D投影）:
  PC1: {pca.explained_variance_ratio_[0]*100:.1f}%
  PC2: {pca.explained_variance_ratio_[1]*100:.1f}%
  总计: {(pca.explained_variance_ratio_[0]+pca.explained_variance_ratio_[1])*100:.1f}%

样本信息:
  总样本数: 150
  特征维度: 4
  类别数: 3"""

    ax6.text(0.1, 0.5, stats_text, fontsize=11,
            verticalalignment='center', bbox=dict(boxstyle='round',
            facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.savefig('kmeans_results.png', dpi=300, bbox_inches='tight')
    print("   - 已保存可视化结果: kmeans_results.png")
    plt.show()


if __name__ == "__main__":
    main()
