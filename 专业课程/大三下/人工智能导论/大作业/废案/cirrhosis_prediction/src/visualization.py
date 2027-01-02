"""
二分类结果可视化模块
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
import shap

plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100


def plot_confusion_matrices(results, save_path=None):
    """
    绘制二分类混淆矩阵
    """
    n_models = len(results)
    fig, axes = plt.subplots(1, n_models, figsize=(5.5*n_models, 4.5))

    if n_models == 1:
        axes = [axes]

    class_labels = ['不良结局 (D+CL)', '存活 (C)']

    for idx, (name, res) in enumerate(results.items()):
        cm = res['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                    xticklabels=class_labels,
                    yticklabels=class_labels,
                    ax=axes[idx], cbar=True, linewidths=0.5)
        axes[idx].set_title(f'{name}', fontsize=13)
        axes[idx].set_xlabel('Predicted', fontsize=11)
        axes[idx].set_ylabel('Actual', fontsize=11)

    plt.suptitle('Confusion Matrix Comparison (2-Class)', fontsize=15, y=1.02)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  混淆矩阵已保存: {save_path}")
    plt.show()


def plot_metrics_comparison(results, save_path=None):
    """
    绘制多模型多指标对比柱状图
    """
    metrics = ['accuracy', 'precision', 'recall', 'f1', 'auc']
    metric_names = ['Accuracy', 'Precision', 'Recall', 'F1', 'AUC']

    model_names = list(results.keys())
    data = {m: [results[name][m] for name in model_names] for m in metrics}

    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(metric_names))
    width = 0.25
    colors = ['#3498db', '#2ecc71', '#e74c3c']

    for i, name in enumerate(model_names):
        offset = (i - 1) * width
        vals = [data[m][i] for m in metrics]
        bars = ax.bar(x + offset, vals, width, label=name,
                      color=colors[i % len(colors)], edgecolor='white', linewidth=0.5)
        # 数值标签
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                    f'{val:.3f}', ha='center', va='bottom', fontsize=8)

    ax.set_ylabel('Score', fontsize=12)
    ax.set_title('Multi-Model Performance Comparison', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(metric_names, fontsize=10)
    ax.set_ylim(0, 1.15)
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  指标对比图已保存: {save_path}")
    plt.show()


def plot_feature_importance(trainer, model_name, feature_desc=None, save_path=None):
    """
    绘制特征重要性
    """
    importance_df = trainer.get_feature_importance(model_name)
    if importance_df is None:
        print(f"  {model_name} 不支持特征重要性")
        return
    
    if feature_desc:
        importance_df['label'] = importance_df['feature'].map(
            lambda x: f"{x}\n({feature_desc.get(x, x)})"
        )
    else:
        importance_df['label'] = importance_df['feature']
    
    top_n = min(10, len(importance_df))
    top = importance_df.head(top_n)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.2, 0.8, top_n))
    ax.barh(range(top_n), top['importance'].values, color=colors, edgecolor='white')
    ax.set_yticks(range(top_n))
    ax.set_yticklabels(top['label'].values, fontsize=10)
    ax.set_xlabel('Importance', fontsize=12)
    ax.set_title(f'Top Features - {model_name}', fontsize=14)
    ax.invert_yaxis()
    
    for i, val in enumerate(top['importance'].values):
        ax.text(val + 0.001, i, f'{val:.4f}', va='center', fontsize=9)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  特征重要性图已保存: {save_path}")
    plt.show()


def plot_shap_summary(model, X_test, feature_names, save_path=None):
    """SHAP可解释分析 (二分类)"""
    print("\n[SHAP分析] 计算SHAP值...")

    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_test)

        # 二分类: shap_values可能是列表 [neg_shap, pos_shap] 或单个数组
        if isinstance(shap_values, list) and len(shap_values) == 2:
            # 取正类(存活C)的SHAP值
            shap_vals = shap_values[1]

            fig, ax = plt.subplots(figsize=(10, 6))
            shap.summary_plot(shap_vals, X_test, feature_names=feature_names,
                              show=False, plot_size=(10, 6))
            plt.title('SHAP - 存活(C)类预测', fontsize=14)
            plt.tight_layout()
            if save_path:
                cls_path = save_path.replace('.png', '_positive_class.png')
                plt.savefig(cls_path, dpi=150, bbox_inches='tight')
                print(f"  SHAP图已保存: {cls_path}")
            plt.show()

            # 平均SHAP值的柱状图 (取绝对值)
            mean_shap = np.abs(shap_vals).mean(axis=0)
            shap_df = pd.DataFrame({'feature': feature_names, 'importance': mean_shap})
            shap_df = shap_df.sort_values('importance', ascending=True)

            fig, ax = plt.subplots(figsize=(10, 7))
            ax.barh(shap_df['feature'], shap_df['importance'], color='#2196F3')
            ax.set_xlabel('Mean |SHAP value|', fontsize=12)
            ax.set_title('Overall SHAP Feature Importance', fontsize=14)
            plt.tight_layout()
            if save_path:
                bar_path = save_path.replace('.png', '_overall_bar.png')
                plt.savefig(bar_path, dpi=150, bbox_inches='tight')
                print(f"  SHAP柱状图已保存: {bar_path}")
            plt.show()
        else:
            fig, ax = plt.subplots(figsize=(10, 6))
            shap.summary_plot(shap_values, X_test, feature_names=feature_names,
                              show=False, plot_size=(10, 6))
            plt.title('SHAP Feature Importance', fontsize=14)
            plt.tight_layout()
            if save_path:
                plt.savefig(save_path, dpi=150, bbox_inches='tight')
            plt.show()

    except Exception as e:
        print(f"  SHAP分析跳过: {e}")
