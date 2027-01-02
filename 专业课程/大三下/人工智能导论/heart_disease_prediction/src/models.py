"""
模型训练模块
包含: Logistic Regression, Random Forest, XGBoost
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, 
    f1_score, roc_auc_score, confusion_matrix,
    roc_curve, classification_report
)
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')


class ModelTrainer:
    """模型训练器: 训练、预测、评估"""
    
    def __init__(self, feature_names):
        self.feature_names = feature_names
        self.models = {}
        self.results = {}
        
    def train_logistic_regression(self, X_train, y_train):
        """训练逻辑回归模型 (基线模型)"""
        print("\n  [训练] Logistic Regression ...")
        model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            C=1.0,               # 正则化强度
            solver='lbfgs'
        )
        model.fit(X_train, y_train)
        self.models['Logistic Regression'] = model
        print(f"  训练完成 | 特征系数非零: {np.sum(model.coef_[0] != 0)}/{len(model.coef_[0])}")
        return model
    
    def train_random_forest(self, X_train, y_train):
        """训练随机森林模型"""
        print("\n  [训练] Random Forest ...")
        model = RandomForestClassifier(
            n_estimators=100,       # 树的数量
            max_depth=10,           # 最大深度
            min_samples_split=5,    # 内部节点再划分所需最小样本数
            min_samples_leaf=2,     # 叶子节点最小样本数
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        self.models['Random Forest'] = model
        print(f"  训练完成 | 使用了{len(model.estimators_)}棵树")
        return model
    
    def train_xgboost(self, X_train, y_train):
        """训练XGBoost模型"""
        print("\n  [训练] XGBoost ...")
        model = xgb.XGBClassifier(
            n_estimators=100,       # 树的数量
            max_depth=5,            # 最大深度
            learning_rate=0.1,      # 学习率
            subsample=0.8,          # 样本采样比例
            colsample_bytree=0.8,   # 特征采样比例
            random_state=42,
            use_label_encoder=False,
            eval_metric='logloss'
        )
        model.fit(X_train, y_train)
        self.models['XGBoost'] = model
        print(f"  训练完成 | 最佳迭代轮数: {model.best_iteration if hasattr(model, 'best_iteration') else 100}")
        return model
    
    def train_all_models(self, X_train, y_train):
        """训练所有模型"""
        print("=" * 50)
        print("开始训练模型")
        print("=" * 50)
        
        self.train_logistic_regression(X_train, y_train)
        self.train_random_forest(X_train, y_train)
        self.train_xgboost(X_train, y_train)
        
        print("\n" + "=" * 50)
        print("所有模型训练完成!")
        print("=" * 50)
        return self.models
    
    def evaluate_model(self, model_name, model, X_test, y_test):
        """评估单个模型"""
        # 预测
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]  # 正类概率
        
        # 计算指标
        result = {
            'model_name': model_name,
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1': f1_score(y_test, y_pred, zero_division=0),
            'auc': roc_auc_score(y_test, y_prob),
            'y_test': y_test,
            'y_pred': y_pred,
            'y_prob': y_prob
        }
        
        # 混淆矩阵
        result['confusion_matrix'] = confusion_matrix(y_test, y_pred)
        
        # ROC曲线数据
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        result['roc_curve'] = (fpr, tpr)
        
        self.results[model_name] = result
        return result
    
    def evaluate_all_models(self, X_test, y_test):
        """评估所有模型并汇总结果"""
        print("\n" + "=" * 50)
        print("模型评估结果")
        print("=" * 50)
        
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
                'F1-Score': f"{res['f1']:.4f}",
                'AUC': f"{res['auc']:.4f}"
            })
        
        summary_df = pd.DataFrame(summary_data)
        print("\n评估指标汇总:")
        print(summary_df.to_string(index=False))
        
        # 找出AUC最高的模型
        best_model = max(self.results.items(), key=lambda x: x[1]['auc'])
        print(f"\n最优模型: {best_model[0]} (AUC = {best_model[1]['auc']:.4f})")
        
        return summary_df
    
    def get_feature_importance(self, model_name):
        """获取特征重要性"""
        model = self.models[model_name]
        
        if hasattr(model, 'feature_importances_'):
            # 树模型 (Random Forest, XGBoost)
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            # 线性模型 (Logistic Regression)
            importances = np.abs(model.coef_[0])
        else:
            return None
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        return importance_df
