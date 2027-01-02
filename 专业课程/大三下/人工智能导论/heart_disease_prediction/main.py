#!/usr/bin/env python3
"""
主程序入口
基于UCI Heart Disease Dataset的心脏病预测系统
模型对比: Logistic Regression / Random Forest / XGBoost
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_heart_disease_data, preprocess_data, get_feature_description
from models import ModelTrainer
from visualization import plot_roc_curves, plot_confusion_matrices, plot_feature_importance, plot_shap_summary


def main():
    """主函数: 完整的数据处理-训练-评估-可视化流程"""
    
    print("=" * 60)
    print("  基于机器学习的心脏病预测系统")
    print("  数据集: UCI Heart Disease (Cleveland)")
    print("  模型: Logistic Regression / Random Forest / XGBoost")
    print("=" * 60)
    
    # ==================== Step 1: 数据加载 ====================
    print("\n" + "=" * 60)
    print("Step 1: 数据加载")
    print("=" * 60)
    df, feature_cols, target_col = load_heart_disease_data()
    
    # ==================== Step 2: 数据预处理 ====================
    print("\n" + "=" * 60)
    print("Step 2: 数据预处理")
    print("=" * 60)
    X_train, X_test, y_train, y_test, final_features, scaler = \
        preprocess_data(df, feature_cols, target_col)
    
    # ==================== Step 3: 模型训练 ====================
    print("\n" + "=" * 60)
    print("Step 3: 模型训练")
    print("=" * 60)
    trainer = ModelTrainer(feature_names=final_features)
    trainer.train_all_models(X_train, y_train)
    
    # ==================== Step 4: 模型评估 ====================
    print("\n" + "=" * 60)
    print("Step 4: 模型评估")
    print("=" * 60)
    summary_df = trainer.evaluate_all_models(X_test, y_test)
    
    # ==================== Step 5: 可视化 ====================
    print("\n" + "=" * 60)
    print("Step 5: 结果可视化")
    print("=" * 60)
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. ROC曲线对比
    print("\n[1/4] 绘制ROC曲线对比图...")
    plot_roc_curves(trainer.results, 
                    save_path=os.path.join(output_dir, 'roc_curves.png'))
    
    # 2. 混淆矩阵
    print("\n[2/4] 绘制混淆矩阵...")
    plot_confusion_matrices(trainer.results,
                            save_path=os.path.join(output_dir, 'confusion_matrices.png'))
    
    # 3. 特征重要性 (XGBoost最优模型)
    print("\n[3/4] 绘制特征重要性图...")
    feature_desc = get_feature_description()
    plot_feature_importance(trainer, 'XGBoost', feature_desc=feature_desc,
                            save_path=os.path.join(output_dir, 'feature_importance.png'))
    
    # 4. SHAP可解释分析 (XGBoost)
    print("\n[4/4] SHAP可解释分析...")
    try:
        plot_shap_summary(trainer.models['XGBoost'], X_test.values, final_features,
                          save_path=os.path.join(output_dir, 'shap_summary.png'))
    except Exception as e:
        print(f"  SHAP分析跳过 (原因: {e})")
    
    # ==================== Step 6: 输出最终总结 ====================
    print("\n" + "=" * 60)
    print("实验完成!")
    print("=" * 60)
    print(f"\n所有结果图表已保存到: {output_dir}/")
    print("  - roc_curves.png          (ROC曲线对比)")
    print("  - confusion_matrices.png  (混淆矩阵)")
    print("  - feature_importance.png  (特征重要性)")
    print("  - shap_summary.png        (SHAP可解释分析)")
    
    # 打印最佳模型
    best_name = max(trainer.results.items(), key=lambda x: x[1]['auc'])[0]
    best_res = trainer.results[best_name]
    print(f"\n最佳模型: {best_name}")
    print(f"  AUC:      {best_res['auc']:.4f}")
    print(f"  Accuracy: {best_res['accuracy']:.4f}")
    print(f"  F1-Score: {best_res['f1']:.4f}")


if __name__ == '__main__':
    main()
