"""
二分类模型训练与评估模块
任务: Cirrhosis患者二分类生存预测 (不良结局D+CL vs 存活C)
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')


CLASS_NAMES = {0: '不良结局 (D+CL)', 1: '存活 (C)'}
CLASS_SHORT = {0: 'D+CL', 1: 'C'}


class ModelTrainer:
    """二分类模型训练器"""

    def __init__(self, feature_names):
        self.feature_names = feature_names
        self.models = {}
        self.results = {}
        self.n_classes = 2

    def train_logistic_regression(self, X_train, y_train):
        """逻辑回归 (基线模型)"""
        print("\n  [训练] Logistic Regression ...")
        model = LogisticRegression(
            max_iter=2000,
            random_state=42,
            C=1.0,
            solver='lbfgs'
        )
        model.fit(X_train, y_train)
        self.models['Logistic Regression'] = model
        print(f"  训练完成")
        return model

    def train_random_forest(self, X_train, y_train):
        """随机森林"""
        print("\n  [训练] Random Forest ...")
        model = RandomForestClassifier(
            n_estimators=200,
            max_depth=12,
            min_samples_split=3,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced',     # 类别不平衡处理
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        self.models['Random Forest'] = model
        print(f"  训练完成 | {len(model.estimators_)}棵树")
        return model

    def train_xgboost(self, X_train, y_train):
        """XGBoost（带类别权重处理不平衡）"""
        print("\n  [训练] XGBoost ...")

        # 计算各类别权重（类别越少权重越大）
        from sklearn.utils.class_weight import compute_sample_weight
        sample_weights = compute_sample_weight('balanced', y_train)

        model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'        # 二分类对数损失
        )
        model.fit(X_train, y_train, sample_weight=sample_weights)
        self.models['XGBoost'] = model
        print(f"  训练完成")
        return model
    
    def train_all_models(self, X_train, y_train):
        """训练全部模型"""
        print("=" * 60)
        print("模型训练")
        print("=" * 60)
        self.train_logistic_regression(X_train, y_train)
        self.train_random_forest(X_train, y_train)
        self.train_xgboost(X_train, y_train)
        print("\n" + "=" * 60)
        print("所有模型训练完成!")
        print("=" * 60)
        return self.models
    
    def evaluate_model(self, model_name, model, X_test, y_test):
        """评估单个模型 (二分类指标)"""
        y_pred = model.predict(X_test)

        # 预测概率 (用于AUC) - 取正类(存活C)的概率
        y_prob = model.predict_proba(X_test)[:, 1]

        # 计算AUC-ROC
        try:
            auc = roc_auc_score(y_test, y_prob)
        except:
            auc = 0.0

        result = {
            'model_name': model_name,
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1': f1_score(y_test, y_pred, zero_division=0),
            'auc': auc,
            'y_test': y_test,
            'y_pred': y_pred,
            'y_prob': y_prob
        }

        result['confusion_matrix'] = confusion_matrix(y_test, y_pred)
        result['classification_report'] = classification_report(
            y_test, y_pred, target_names=['不良结局(D+CL)', '存活(C)']
        )

        self.results[model_name] = result
        return result
    
    def evaluate_all_models(self, X_test, y_test):
        """评估所有模型"""
        print("\n" + "=" * 60)
        print("模型评估结果")
        print("=" * 60)

        for name, model in self.models.items():
            self.evaluate_model(name, model, X_test, y_test)

        # 汇总表格
        summary_data = []
        for name, res in self.results.items():
            summary_data.append({
                '模型': name,
                'Accuracy': f"{res['accuracy']:.4f}",
                'Precision': f"{res['precision']:.4f}",
                'Recall': f"{res['recall']:.4f}",
                'F1': f"{res['f1']:.4f}",
                'AUC': f"{res['auc']:.4f}"
            })

        summary_df = pd.DataFrame(summary_data)
        print("\n二分类评估指标汇总:")
        print(summary_df.to_string(index=False))

        # 最优模型（按F1）
        best_model = max(self.results.items(), key=lambda x: x[1]['f1'])
        print(f"\n最优模型: {best_model[0]}")
        print(f"  F1:      {best_model[1]['f1']:.4f}")
        print(f"  Accuracy: {best_model[1]['accuracy']:.4f}")
        print(f"  AUC:     {best_model[1]['auc']:.4f}")

        return summary_df
    
    def get_feature_importance(self, model_name):
        """获取特征重要性"""
        model = self.models[model_name]
        
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            # 二分类: coef_ shape = (1, n_features) 或 (n_features,)
            importances = np.abs(model.coef_).flatten()
        else:
            return None
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def print_classification_reports(self):
        """打印每个模型的详细分类报告"""
        print("\n" + "=" * 60)
        print("各模型详细分类报告")
        print("=" * 60)
        for name, res in self.results.items():
            print(f"\n--- {name} ---")
            print(res['classification_report'])
