import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, recall_score


def run_subgroup_analysis(model, X_test_df, y_test, test_metadata):
    merged = test_metadata.copy()
    merged["y_true"] = y_test
    merged["y_pred"] = model.predict(X_test_df)

    rows = []
    for column in ["sex", "age_group"]:
        for value in sorted(merged[column].dropna().unique()):
            subset = merged[merged[column] == value]
            if len(subset) == 0:
                continue
            rows.append(
                {
                    "group_type": column,
                    "group_value": value,
                    "n_samples": len(subset),
                    "accuracy": accuracy_score(subset["y_true"], subset["y_pred"]),
                    "recall": recall_score(subset["y_true"], subset["y_pred"], zero_division=0),
                    "f1": f1_score(subset["y_true"], subset["y_pred"], zero_division=0),
                }
            )
    return pd.DataFrame(rows)

