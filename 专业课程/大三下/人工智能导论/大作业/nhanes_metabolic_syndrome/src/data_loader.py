import os
from functools import reduce

import pandas as pd

from config import (
    ADULT_AGE_MIN,
    MODULE_FILE_CANDIDATES,
    MODULE_VARIABLES,
    OPTIONAL_MODULES,
    PROCESSED_DATA_DIR,
    RAW_DATA_DIR,
    REQUIRED_MODULES,
)
from label_builder import build_labels_and_auxiliary_features


def _list_raw_files():
    if not os.path.exists(RAW_DATA_DIR):
        raise FileNotFoundError(
            f"未找到原始数据目录: {RAW_DATA_DIR}\n请先创建目录并放入 NHANES 原始文件。"
        )
    files = []
    for name in os.listdir(RAW_DATA_DIR):
        path = os.path.join(RAW_DATA_DIR, name)
        if os.path.isfile(path):
            files.append(path)
    return files


def _find_module_file(module_name):
    raw_files = _list_raw_files()
    candidates = MODULE_FILE_CANDIDATES[module_name]
    normalized = {os.path.basename(path).upper(): path for path in raw_files}

    for candidate in candidates:
        for file_name, file_path in normalized.items():
            stem = os.path.splitext(file_name)[0]
            if candidate.upper() in stem:
                return file_path

    raise FileNotFoundError(
        f"未找到模块 {module_name} 对应文件。请检查 data/raw/ 下是否包含 {candidates} 之一。"
    )


def _read_table(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".xpt":
        with open(path, "rb") as handle:
            df = pd.read_sas(handle, format="xport")
    elif ext == ".csv":
        df = pd.read_csv(path)
    elif ext in [".xlsx", ".xls"]:
        df = pd.read_excel(path)
    elif ext == ".parquet":
        df = pd.read_parquet(path)
    else:
        raise ValueError(f"暂不支持的数据格式: {ext}")

    df.columns = [str(col).upper() for col in df.columns]
    return df


def _select_and_rename_columns(df, module_name):
    mapping = MODULE_VARIABLES[module_name]
    existing = {raw: new for raw, new in mapping.items() if raw in df.columns}
    if "SEQN" not in existing:
        raise ValueError(f"{module_name} 模块缺少 SEQN 字段，无法合并。")
    return df[list(existing.keys())].rename(columns=existing)


def load_module(module_name):
    path = _find_module_file(module_name)
    print(f"  读取模块 {module_name}: {os.path.basename(path)}")
    df = _read_table(path)
    return _select_and_rename_columns(df, module_name)


def load_optional_module(module_name):
    try:
        return load_module(module_name)
    except FileNotFoundError:
        print(f"  可选模块缺失，跳过: {module_name}")
        return None


def build_analysis_dataset():
    required_frames = [load_module(name) for name in REQUIRED_MODULES]
    merged = reduce(
        lambda left, right: pd.merge(left, right, on="seqn", how="inner"),
        required_frames,
    )

    for module_name in OPTIONAL_MODULES:
        optional_df = load_optional_module(module_name)
        if optional_df is not None:
            merged = pd.merge(merged, optional_df, on="seqn", how="left")

    merged = merged[merged["age"] >= ADULT_AGE_MIN].copy()

    merged["sex"] = merged["sex"].map({1: "male", 2: "female"})
    merged["sbp_mean"] = merged[[c for c in merged.columns if c.startswith("sbp_")]].mean(axis=1, skipna=True)
    merged["dbp_mean"] = merged[[c for c in merged.columns if c.startswith("dbp_")]].mean(axis=1, skipna=True)

    required_label_columns = [
        "sex",
        "waist_cm",
        "triglycerides",
        "hdl_cholesterol",
        "sbp_mean",
        "dbp_mean",
        "fasting_glucose",
    ]
    merged = merged.dropna(subset=required_label_columns).copy()

    dataset = build_labels_and_auxiliary_features(merged)

    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    dataset.to_csv(
        os.path.join(PROCESSED_DATA_DIR, "nhanes_metabolic_syndrome_analysis_dataset.csv"),
        index=False,
        encoding="utf-8-sig",
    )
    pd.DataFrame(
        [
            {"module": name, "status": "required"} for name in REQUIRED_MODULES
        ]
        + [
            {
                "module": name,
                "status": "optional",
                "present": "yes" if any(col in dataset.columns for col in MODULE_VARIABLES[name].values()) else "no",
            }
            for name in OPTIONAL_MODULES
        ]
    ).to_csv(
        os.path.join(PROCESSED_DATA_DIR, "module_availability_summary.csv"),
        index=False,
        encoding="utf-8-sig",
    )

    print(f"  合并后样本量: {len(dataset)}")
    print(f"  代谢综合征阳性比例: {dataset['metabolic_syndrome'].mean()*100:.2f}%")
    return dataset
