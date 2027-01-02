import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from config import RANDOM_STATE, TEST_SIZE


def get_train_test_indices(dataset):
    indices = dataset.index.to_list()
    train_index, test_index = train_test_split(
        indices,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=dataset["metabolic_syndrome"],
    )
    return train_index, test_index


def prepare_datasets(dataset, feature_columns, train_index=None, test_index=None):
    feature_columns = [col for col in feature_columns if col in dataset.columns]
    if not feature_columns:
        raise ValueError("No valid feature columns were provided for modeling.")

    metadata_columns = ["seqn", "age", "sex", "age_group"]

    if train_index is None or test_index is None:
        train_index, test_index = get_train_test_indices(dataset)

    X_train = dataset.loc[train_index, feature_columns].copy()
    X_test = dataset.loc[test_index, feature_columns].copy()
    y_train = dataset.loc[train_index, "metabolic_syndrome"].copy()
    y_test = dataset.loc[test_index, "metabolic_syndrome"].copy()
    meta_train = dataset.loc[train_index, metadata_columns].copy()
    meta_test = dataset.loc[test_index, metadata_columns].copy()

    numeric_columns = X_train.select_dtypes(include=["number"]).columns.tolist()
    categorical_columns = [col for col in X_train.columns if col not in numeric_columns]

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_columns),
            ("cat", categorical_transformer, categorical_columns),
        ]
    )

    X_train_array = preprocessor.fit_transform(X_train)
    X_test_array = preprocessor.transform(X_test)

    feature_names = preprocessor.get_feature_names_out().tolist()
    feature_names = [name.replace("num__", "").replace("cat__", "") for name in feature_names]

    X_train_df = pd.DataFrame(X_train_array, columns=feature_names, index=X_train.index)
    X_test_df = pd.DataFrame(X_test_array, columns=feature_names, index=X_test.index)

    return {
        "X_train": X_train_df,
        "X_test": X_test_df,
        "X_train_df": X_train_df,
        "X_test_df": X_test_df,
        "y_train": y_train,
        "y_test": y_test,
        "feature_names": feature_names,
        "raw_feature_columns": feature_columns,
        "preprocessor": preprocessor,
        "train_metadata": meta_train,
        "test_metadata": meta_test,
        "train_index": train_index,
        "test_index": test_index,
    }
