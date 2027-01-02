"""
可视化模块
包含: ROC曲线、混淆矩阵、特征重要性
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import shap

# 设置中文字体
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['figure.dpi'] = 100


def plot_roc_curves(results, save_path=None):
    """
    绘制多个模型的ROC曲线对比
    results: 模型评估结果字典
    """
    fig, ax = plt.subplots(figsize=(8, 6))
    
    colors = {'Logistic Regression': '#3498db', 
              'Random Forest': '#2ecc71', 
              'XGBoost': '#e74c3c'}
    
    for name, res in results.items():
        fpr, tpr = res['roc_curve']
        auc = res['auc']
        color = colors.get(name, '#333333')
        ax.plot(fpr, tpr, color=color, linewidth=2, 
                label=f'{name} (AUC = {auc:.4f})')
    
    # 对角线
    ax.plot([0, 1], [0, 1], 'k--', linewidth=1, alpha=0.5, label='Random')
    
    ax.set_xlabel('False Positive Rate', fontsize=12)
    ax.set_ylabel('True Positive Rate', fontsize=12)
    ax.set_title('ROC Curve Comparison', fontsize=14)
    ax.legend(loc='lower right', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_xlim([0, 1])
    ax.set_ylim([0, 1.02])
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  ROC曲线已保存: {save_path}")
    plt.show()


def plot_confusion_matrices(results, save_path=None):
    """
    绘制所有模型的混淆矩阵
    """
    n_models = len(results)
    fig, axes = plt.subplots(1, n_models, figsize=(5*n_models, 4))
    
    if n_models == 1:
        axes = [axes]
    
    for idx, (name, res) in enumerate(results.items()):
        cm = res['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=['No Disease', 'Disease'],
                    yticklabels=['No Disease', 'Disease'],
                    ax=axes[idx], cbar=True)
        axes[idx].set_title(f'{name}', fontsize=12)
        axes[idx].set_xlabel('Predicted', fontsize=10)
        axes[idx].set_ylabel('Actual', fontsize=10)
    
    plt.suptitle('Confusion Matrix Comparison', fontsize=14, y=1.02)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  混淆矩阵已保存: {save_path}")
    plt.show()


def plot_feature_importance(trainer, model_name, feature_desc=None, save_path=None):
    """
    绘制特征重要性柱状图
    trainer: ModelTrainer实例
    model_name: 模型名称
    feature_desc: 特征中文说明字典
    """
    importance_df = trainer.get_feature_importance(model_name)
    if importance_df is None:
        print(f"  {model_name} 不支持特征重要性")
        return
    
    # 合并中文说明
    if feature_desc:
        importance_df['desc'] = importance_df['feature'].map(feature_desc)
        importance_df['label'] = importance_df['feature'] + '\n(' + importance_df['desc'] + ')'
    else:
        importance_df['label'] = importance_df['feature']
    
    # 取前10个特征
    top_n = min(10, len(importance_df))
    top_features = importance_df.head(top_n)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.RdYlGn(np.linspace(0.2, 0.8, top_n))
    bars = ax.barh(range(top_n), top_features['importance'].values, 
                   color=colors, edgecolor='white', linewidth=0.5)
    ax.set_yticks(range(top_n))
    ax.set_yticklabels(top_features['label'].values, fontsize=10)
    ax.set_xlabel('Importance', fontsize=12)
    ax.set_title(f'Feature Importance - {model_name}', fontsize=14)
    ax.invert_yaxis()
    
    # 添加数值标签
    for bar, val in zip(bars, top_features['importance'].values):
        ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2,
                f'{val:.4f}', va='center', fontsize=9)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  特征重要性图已保存: {save_path}")
    plt.show()


def plot_shap_summary(model, X_test, feature_names, save_path=None):
    """
    使用SHAP绘制特征重要性(模型可解释性分析)
    """
    print("\n[SHAP分析] 正在计算SHAP值...")
    
    # 创建 explainer
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)
    
    # 对于二分类，shap_values可能是列表 [neg_shap, pos_shap]
    if isinstance(shap_values, list):
        shap_vals = shap_values[1]  # 使用正类的SHAP值
    else:
        shap_vals = shap_values
    
    # Summary plot (特征重要性排序)
    fig, ax = plt.subplots(figsize=(10, 6))
    shap.summary_plot(shap_vals, X_test, feature_names=feature_names, 
                      show=False, plot_size=(10, 6))
    plt.title('SHAP Feature Importance', fontsize=14)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  SHAP图已保存: {save_path}")
    plt.show()
    
    # Bar plot (简化版)
    fig, ax = plt.subplots(figsize=(10, 6))
    shap.summary_plot(shap_vals, X_test, feature_names=feature_names,
                      plot_type="bar", show=False, plot_size=(10, 6))
    plt.title('SHAP Feature Importance (Mean |SHAP value|)', fontsize=14)
    plt.tight_layout()
    if save_path:
        bar_path = save_path.replace('.png', '_bar.png')
        plt.savefig(bar_path, dpi=150, bbox_inches='tight')
        print(f"  SHAP柱状图已保存: {bar_path}")
    plt.show()
    
    return shap_vals
