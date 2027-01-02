#!/usr/bin/env python3

import os
import sys
import warnings

import pandas as pd

warnings.filterwarnings("ignore")

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(PROJECT_DIR, "src")
LOCAL_DEPS_DIR = os.path.join(PROJECT_DIR, ".deps")
if os.path.isdir(LOCAL_DEPS_DIR):
    sys.path.insert(0, LOCAL_DEPS_DIR)
sys.path.insert(0, SRC_DIR)

from analysis import run_subgroup_analysis
from config import (
    EXPERIMENT_LABELS,
    FEATURE_GROUPS,
    OUTPUT_FIGURES_DIR,
    OUTPUT_TABLES_DIR,
    PROGRESSIVE_COMPARISON_EXPERIMENTS,
    STAGE_FRAMEWORK_EXPERIMENTS,
)
from data_loader import build_analysis_dataset
from models import ModelTrainer
from preprocess import get_train_test_indices, prepare_datasets
from visualization import (
    plot_confusion_matrices,
    plot_experiment_summary,
    plot_feature_importance,
    plot_metrics_comparison,
    plot_progressive_performance,
    plot_shap_summary,
)


def run_single_experiment(dataset, experiment_id, train_index, test_index):
    feature_columns = FEATURE_GROUPS[experiment_id]
    prepared = prepare_datasets(
        dataset,
        feature_columns=feature_columns,
        train_index=train_index,
        test_index=test_index,
    )

    trainer = ModelTrainer(feature_names=prepared["feature_names"])
    trainer.train_all_models(prepared["X_train"], prepared["y_train"])
    summary_df = trainer.evaluate_all_models(prepared["X_test"], prepared["y_test"])
    summary_df["experiment_id"] = experiment_id
    summary_df["experiment_label"] = EXPERIMENT_LABELS[experiment_id]
    summary_df["n_features"] = len(prepared["raw_feature_columns"])
    summary_df["feature_list"] = ", ".join(prepared["raw_feature_columns"])

    best_model_name = trainer.get_best_model_name(metric="f1")
    best_result = trainer.results[best_model_name]
    best_row = {
        "experiment_id": experiment_id,
        "experiment_label": EXPERIMENT_LABELS[experiment_id],
        "best_model": best_model_name,
        "accuracy": best_result["accuracy"],
        "precision": best_result["precision"],
        "recall": best_result["recall"],
        "f1": best_result["f1"],
        "auc": best_result["auc"],
        "n_features": len(prepared["raw_feature_columns"]),
        "feature_list": ", ".join(prepared["raw_feature_columns"]),
    }

    return {
        "prepared": prepared,
        "trainer": trainer,
        "summary_df": summary_df,
        "best_model_name": best_model_name,
        "best_row": best_row,
    }


def choose_tree_model_name(trainer, preferred_order=None):
    preferred_order = preferred_order or ["Random Forest", "XGBoost"]
    for model_name in preferred_order:
        if model_name in trainer.models:
            return model_name
    return None


def main():
    os.makedirs(OUTPUT_FIGURES_DIR, exist_ok=True)
    os.makedirs(OUTPUT_TABLES_DIR, exist_ok=True)

    print("=" * 72)
    print("NHANES Metabolic Syndrome Screening and Clinical Refinement")
    print("Data scope: NHANES 2017-March 2020 Pre-pandemic")
    print("Models: Logistic Regression / Random Forest / XGBoost")
    print("=" * 72)

    print("\n[1/6] Building analysis dataset")
    dataset = build_analysis_dataset()
    train_index, test_index = get_train_test_indices(dataset)

    print("\n[2/6] Running feature-group experiments")
    experiment_outputs = {}
    all_model_rows = []
    best_model_rows = []

    for experiment_id in FEATURE_GROUPS:
        print(f"\n>>> Experiment: {EXPERIMENT_LABELS[experiment_id]}")
        output = run_single_experiment(dataset, experiment_id, train_index, test_index)
        output["trainer"].print_classification_reports()
        experiment_outputs[experiment_id] = output
        all_model_rows.append(output["summary_df"])
        best_model_rows.append(output["best_row"])

    all_metrics_df = pd.concat(all_model_rows, ignore_index=True)
    best_models_df = pd.DataFrame(best_model_rows)

    all_metrics_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "all_experiment_model_metrics.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    primary_summary_df = experiment_outputs["primary_screening"]["summary_df"]
    primary_summary_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "model_metrics_summary.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    stage_df = (
        best_models_df[best_models_df["experiment_id"].isin(STAGE_FRAMEWORK_EXPERIMENTS)]
        .copy()
        .set_index("experiment_id")
        .loc[STAGE_FRAMEWORK_EXPERIMENTS]
        .reset_index()
    )
    progressive_df = (
        best_models_df[best_models_df["experiment_id"].isin(PROGRESSIVE_COMPARISON_EXPERIMENTS)]
        .copy()
        .set_index("experiment_id")
        .loc[PROGRESSIVE_COMPARISON_EXPERIMENTS]
        .reset_index()
    )

    stage_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "stage_framework_comparison.csv"),
        index=False,
        encoding="utf-8-sig",
    )
    progressive_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "progressive_information_comparison.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    print("\n[3/6] Exporting figures")
    primary_output = experiment_outputs["primary_screening"]
    plot_confusion_matrices(
        primary_output["trainer"].results,
        save_path=os.path.join(OUTPUT_FIGURES_DIR, "confusion_matrices.png"),
    )
    plot_metrics_comparison(
        primary_output["trainer"].results,
        save_path=os.path.join(OUTPUT_FIGURES_DIR, "metrics_comparison.png"),
    )
    plot_experiment_summary(
        stage_df,
        label_column="experiment_label",
        save_path=os.path.join(OUTPUT_FIGURES_DIR, "stage_framework_comparison.png"),
        title="Stage 1 vs Stage 2 Best-Model Performance",
    )
    plot_progressive_performance(
        progressive_df,
        label_column="experiment_label",
        save_path=os.path.join(OUTPUT_FIGURES_DIR, "progressive_information_comparison.png"),
        title="Performance Trend with Progressive Information Addition",
    )
    primary_tree_model = choose_tree_model_name(primary_output["trainer"])
    if primary_tree_model is not None:
        plot_feature_importance(
            primary_output["trainer"],
            primary_tree_model,
            save_path=os.path.join(OUTPUT_FIGURES_DIR, "feature_importance_primary_screening.png"),
        )
        plot_shap_summary(
            primary_output["trainer"].models[primary_tree_model],
            primary_output["prepared"]["X_test_df"],
            primary_output["prepared"]["feature_names"],
            save_path=os.path.join(OUTPUT_FIGURES_DIR, "shap_summary_primary_screening.png"),
        )

    refined_output = experiment_outputs["refined_clinical"]
    refined_tree_model = choose_tree_model_name(
        refined_output["trainer"],
        preferred_order=[refined_output["best_model_name"], "Random Forest", "XGBoost"],
    )
    if refined_tree_model is not None:
        plot_feature_importance(
            refined_output["trainer"],
            refined_tree_model,
            save_path=os.path.join(OUTPUT_FIGURES_DIR, "feature_importance_refined_clinical.png"),
        )
        plot_shap_summary(
            refined_output["trainer"].models[refined_tree_model],
            refined_output["prepared"]["X_test_df"],
            refined_output["prepared"]["feature_names"],
            save_path=os.path.join(OUTPUT_FIGURES_DIR, "shap_summary_refined_clinical.png"),
        )

    print("\n[4/6] Running subgroup analysis for Stage 1 best model")
    subgroup_df = run_subgroup_analysis(
        primary_output["trainer"].models[primary_output["best_model_name"]],
        primary_output["prepared"]["X_test_df"],
        primary_output["prepared"]["y_test"],
        primary_output["prepared"]["test_metadata"],
    )
    subgroup_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "subgroup_metrics.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    print("\n[5/6] Saving best-model summary")
    best_models_df.to_csv(
        os.path.join(OUTPUT_TABLES_DIR, "best_model_by_experiment.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    print("\n[6/6] Completed")
    print(f"Figures directory: {OUTPUT_FIGURES_DIR}")
    print(f"Tables directory: {OUTPUT_TABLES_DIR}")


if __name__ == "__main__":
    main()
