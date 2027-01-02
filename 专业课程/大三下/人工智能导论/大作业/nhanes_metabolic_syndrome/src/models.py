import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.utils.class_weight import compute_sample_weight
import xgboost as xgb

from config import RANDOM_STATE


class ModelTrainer:
    def __init__(self, feature_names):
        self.feature_names = feature_names
        self.models = {}
        self.results = {}
        self.summary_df = None

    def train_logistic_regression(self, X_train, y_train):
        model = LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            class_weight="balanced",
            random_state=RANDOM_STATE,
        )
        model.fit(X_train, y_train)
        self.models["Logistic Regression"] = model

    def train_random_forest(self, X_train, y_train):
        model = RandomForestClassifier(
            n_estimators=300,
            max_depth=10,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        )
        model.fit(X_train, y_train)
        self.models["Random Forest"] = model

    def train_xgboost(self, X_train, y_train):
        sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)
        model = xgb.XGBClassifier(
            n_estimators=300,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=RANDOM_STATE,
            eval_metric="logloss",
        )
        model.fit(X_train, y_train, sample_weight=sample_weights)
        self.models["XGBoost"] = model

    def train_all_models(self, X_train, y_train):
        self.train_logistic_regression(X_train, y_train)
        self.train_random_forest(X_train, y_train)
        self.train_xgboost(X_train, y_train)

    def evaluate_model(self, name, model, X_test, y_test):
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        result = {
            "model_name": name,
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred, zero_division=0),
            "recall": recall_score(y_test, y_pred, zero_division=0),
            "f1": f1_score(y_test, y_pred, zero_division=0),
            "auc": roc_auc_score(y_test, y_prob),
            "y_test": y_test,
            "y_pred": y_pred,
            "y_prob": y_prob,
            "confusion_matrix": confusion_matrix(y_test, y_pred),
            "classification_report": classification_report(
                y_test,
                y_pred,
                target_names=["No MetS", "MetS"],
                zero_division=0,
            ),
        }
        self.results[name] = result
        return result

    def evaluate_all_models(self, X_test, y_test):
        rows = []
        for name, model in self.models.items():
            result = self.evaluate_model(name, model, X_test, y_test)
            rows.append(
                {
                    "model": name,
                    "accuracy": result["accuracy"],
                    "precision": result["precision"],
                    "recall": result["recall"],
                    "f1": result["f1"],
                    "auc": result["auc"],
                }
            )
        summary_df = pd.DataFrame(rows).sort_values(by="f1", ascending=False).reset_index(drop=True)
        self.summary_df = summary_df
        print(summary_df.to_string(index=False))
        return summary_df

    def get_best_model_name(self, metric="f1"):
        if self.summary_df is None or self.summary_df.empty:
            raise ValueError("Model summary is not available. Run evaluation first.")
        return self.summary_df.sort_values(by=metric, ascending=False).iloc[0]["model"]

    def get_feature_importance(self, model_name):
        model = self.models[model_name]
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
        elif hasattr(model, "coef_"):
            importances = np.abs(model.coef_).flatten()
        else:
            return None
        return (
            pd.DataFrame({"feature": self.feature_names, "importance": importances})
            .sort_values(by="importance", ascending=False)
            .reset_index(drop=True)
        )

    def print_classification_reports(self):
        for name, result in self.results.items():
            print(f"\n--- {name} ---")
            print(result["classification_report"])
