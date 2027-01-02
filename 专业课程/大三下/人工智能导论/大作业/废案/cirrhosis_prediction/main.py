#!/usr/bin/env python3
"""
主程序: Cirrhosis Patient Survival Prediction
基于Mayo Clinic PBC研究数据 (1974-1984)
二分类任务: 不良结局(D+CL) / 存活(C)
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_cirrhosis_data, preprocess_data, get_feature_description, get_clinical_background
from models import ModelTrainer
from visualization import plot_confusion_matrices, plot_metrics_comparison, plot_feature_importance, plot_shap_summary


def main():
    print("=" * 70)
    print("  基于机器学习的肝硬化患者生存预测")
    print("  数据集: Mayo Clinic PBC Study (1974-1984)")
    print("  任务: 二分类 (不良结局D+CL / 存活C)")
    print("  模型: Logistic Regression / Random Forest / XGBoost")
    print("=" * 70)

    # Step 1: 加载数据
    print("\n" + "=" * 70)
    print("Step 1: 数据加载")
    print("=" * 70)
    df, feature_cols, target_col = load_cirrhosis_data()

    # Step 2: 预处理
    print("\n" + "=" * 70)
    print("Step 2: 数据预处理")
    print("=" * 70)
    X_train, X_test, y_train, y_test, final_features, scaler = \
        preprocess_data(df, feature_cols, target_col)

    # Step 3: 训练模型
    print("\n" + "=" * 70)
    print("Step 3: 模型训练")
    print("=" * 70)
    trainer = ModelTrainer(feature_names=final_features)
    trainer.train_all_models(X_train, y_train)

    # Step 4: 评估
    print("\n" + "=" * 70)
    print("Step 4: 模型评估")
    print("=" * 70)
    summary_df = trainer.evaluate_all_models(X_test, y_test)
    trainer.print_classification_reports()

    # Step 5: 可视化
    print("\n" + "=" * 70)
    print("Step 5: 结果可视化")
    print("=" * 70)

    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)

    print("\n[1/4] 混淆矩阵...")
    plot_confusion_matrices(trainer.results,
                            save_path=os.path.join(output_dir, 'confusion_matrices.png'))

    print("\n[2/4] 多指标对比...")
    plot_metrics_comparison(trainer.results,
                            save_path=os.path.join(output_dir, 'metrics_comparison.png'))

    print("\n[3/4] 特征重要性...")
    feature_desc = get_feature_description()
    plot_feature_importance(trainer, 'Random Forest', feature_desc=feature_desc,
                            save_path=os.path.join(output_dir, 'feature_importance.png'))

    print("\n[4/4] SHAP分析...")
    plot_shap_summary(trainer.models['Random Forest'], X_test.values, final_features,
                      save_path=os.path.join(output_dir, 'shap_summary.png'))

    # Step 6: 总结
    print("\n" + "=" * 70)
    print("实验完成!")
    print("=" * 70)
    print(f"\n结果图表保存至: {output_dir}/")
    print("  - confusion_matrices.png   (混淆矩阵)")
    print("  - metrics_comparison.png   (多指标对比)")
    print("  - feature_importance.png   (特征重要性)")
    print("  - shap_summary*.png        (SHAP可解释分析)")

    best = max(trainer.results.items(), key=lambda x: x[1]['f1'])
    print(f"\n最优模型: {best[0]}")
    print(f"  F1:      {best[1]['f1']:.4f}")
    print(f"  Accuracy: {best[1]['accuracy']:.4f}")
    print(f"  AUC:     {best[1]['auc']:.4f}")

    print("\n" + "=" * 70)
    print("临床背景")
    print("=" * 70)
    print(get_clinical_background())


if __name__ == '__main__':
    main()
