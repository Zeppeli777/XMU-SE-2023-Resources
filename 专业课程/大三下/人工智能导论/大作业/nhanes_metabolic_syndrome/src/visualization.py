import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.unicode_minus"] = False


def plot_confusion_matrices(results, save_path=None):
    model_names = list(results.keys())
    fig, axes = plt.subplots(1, len(model_names), figsize=(5 * len(model_names), 4))
    if len(model_names) == 1:
        axes = [axes]

    for idx, name in enumerate(model_names):
        cm = results[name]["confusion_matrix"]
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=["Pred 0", "Pred 1"],
            yticklabels=["True 0", "True 1"],
            ax=axes[idx],
        )
        axes[idx].set_title(name)

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    plt.close()


def plot_metrics_comparison(results, save_path=None):
    metrics = ["accuracy", "precision", "recall", "f1", "auc"]
    rows = []
    for name, result in results.items():
        row = {"model": name}
        for metric in metrics:
            row[metric] = result[metric]
        rows.append(row)

    df = pd.DataFrame(rows)
    melted = df.melt(id_vars="model", value_vars=metrics, var_name="metric", value_name="score")

    plt.figure(figsize=(10, 6))
    sns.barplot(data=melted, x="metric", y="score", hue="model")
    plt.ylim(0, 1.05)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    plt.close()


def plot_feature_importance(trainer, model_name, save_path=None, top_n=15):
    importance_df = trainer.get_feature_importance(model_name)
    if importance_df is None:
        return
    top_df = importance_df.head(top_n).sort_values(by="importance", ascending=True)

    plt.figure(figsize=(10, 7))
    plt.barh(top_df["feature"], top_df["importance"], color="#4C78A8")
    plt.title(f"Top {top_n} Features - {model_name}")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    plt.close()


def plot_shap_summary(model, X_test_df, feature_names, save_path=None):
    if not hasattr(model, "feature_importances_"):
        return

    try:
        import shap

        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_test_df)
        values = shap_values[1] if isinstance(shap_values, list) and len(shap_values) == 2 else shap_values

        shap.summary_plot(values, X_test_df, feature_names=feature_names, show=False)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, bbox_inches="tight")
        plt.close()
    except Exception as exc:
        print(f"SHAP plot generation failed: {exc}")


def plot_experiment_summary(summary_df, label_column, save_path=None, metrics=None, title=None):
    if summary_df.empty:
        return

    metrics = metrics or ["accuracy", "recall", "f1", "auc"]
    melted = summary_df[[label_column] + metrics].melt(
        id_vars=label_column,
        value_vars=metrics,
        var_name="metric",
        value_name="score",
    )

    plt.figure(figsize=(10, 6))
    sns.barplot(data=melted, x=label_column, y="score", hue="metric")
    plt.ylim(0, 1.05)
    plt.xticks(rotation=15, ha="right")
    if title:
        plt.title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    plt.close()


def plot_progressive_performance(summary_df, label_column, save_path=None, metrics=None, title=None):
    if summary_df.empty:
        return

    metrics = metrics or ["accuracy", "recall", "f1", "auc"]
    positions = np.arange(len(summary_df))

    plt.figure(figsize=(10, 6))
    for metric in metrics:
        plt.plot(positions, summary_df[metric], marker="o", linewidth=2, label=metric.upper())

    plt.xticks(positions, summary_df[label_column], rotation=15, ha="right")
    plt.ylim(0, 1.05)
    plt.legend()
    if title:
        plt.title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, bbox_inches="tight")
    plt.close()
