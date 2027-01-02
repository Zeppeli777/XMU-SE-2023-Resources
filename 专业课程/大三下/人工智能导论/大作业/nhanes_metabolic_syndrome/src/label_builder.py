import pandas as pd

from config import METABOLIC_SYNDROME_RULES


def build_labels_and_auxiliary_features(df):
    data = df.copy()

    rules = METABOLIC_SYNDROME_RULES

    data["high_waist"] = (
        ((data["sex"] == "male") & (data["waist_cm"] >= rules["waist_male_cm"]))
        | ((data["sex"] == "female") & (data["waist_cm"] >= rules["waist_female_cm"]))
    ).astype(int)

    data["high_triglycerides"] = (data["triglycerides"] >= rules["triglycerides_mg_dl"]).astype(int)

    data["low_hdl"] = (
        ((data["sex"] == "male") & (data["hdl_cholesterol"] < rules["hdl_male_mg_dl"]))
        | ((data["sex"] == "female") & (data["hdl_cholesterol"] < rules["hdl_female_mg_dl"]))
    ).astype(int)

    data["high_blood_pressure"] = (
        (data["sbp_mean"] >= rules["sbp_mmhg"])
        | (data["dbp_mean"] >= rules["dbp_mmhg"])
    ).astype(int)

    data["high_fasting_glucose"] = (
        data["fasting_glucose"] >= rules["fasting_glucose_mg_dl"]
    ).astype(int)

    components = [
        "high_waist",
        "high_triglycerides",
        "low_hdl",
        "high_blood_pressure",
        "high_fasting_glucose",
    ]

    data["metabolic_component_count"] = data[components].sum(axis=1)
    data["metabolic_syndrome"] = (
        data["metabolic_component_count"] >= rules["minimum_positive_components"]
    ).astype(int)

    data["smoking_status"] = _derive_smoking_status(data)
    data["alcohol_use"] = _derive_alcohol_use(data)
    data["physical_activity"] = _derive_physical_activity(data)
    data["age_group"] = pd.cut(
        data["age"],
        bins=[20, 40, 60, 120],
        labels=["20-39", "40-59", "60+"],
        right=False,
    ).astype(str)

    return data


def _derive_smoking_status(df):
    smoked = df.get("smoked_100_cigarettes")
    freq = df.get("smoking_frequency")

    if smoked is None:
        return pd.Series(["unknown"] * len(df), index=df.index)

    result = pd.Series(["unknown"] * len(df), index=df.index)
    result.loc[smoked == 2] = "never"
    result.loc[smoked == 1] = "ever"

    if freq is not None:
        result.loc[freq.isin([1, 2])] = "current"
        result.loc[freq == 3] = "former"
    return result


def _derive_alcohol_use(df):
    had_alcohol = df.get("had_12_alcohol_drinks_1y")
    freq = df.get("drinking_frequency")

    if had_alcohol is None:
        return pd.Series(["unknown"] * len(df), index=df.index)

    result = pd.Series(["unknown"] * len(df), index=df.index)
    result.loc[had_alcohol == 2] = "no"
    result.loc[had_alcohol == 1] = "yes"
    if freq is not None:
        result.loc[(had_alcohol == 1) & freq.notna()] = "current"
    return result


def _derive_physical_activity(df):
    vigorous = df.get("vigorous_activity")
    moderate = df.get("moderate_activity")

    if vigorous is None and moderate is None:
        return pd.Series(["unknown"] * len(df), index=df.index)

    result = pd.Series(["unknown"] * len(df), index=df.index)
    if vigorous is not None:
        result.loc[vigorous == 1] = "active"
    if moderate is not None:
        result.loc[moderate == 1] = "active"
    if vigorous is not None:
        result.loc[(vigorous == 2) & (result == "unknown")] = "inactive"
    if moderate is not None:
        result.loc[(moderate == 2) & (result == "unknown")] = "inactive"
    return result

