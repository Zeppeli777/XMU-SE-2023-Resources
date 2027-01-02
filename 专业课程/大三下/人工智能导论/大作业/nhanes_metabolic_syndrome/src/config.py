import os


PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
OUTPUT_FIGURES_DIR = os.path.join(OUTPUT_DIR, "figures")
OUTPUT_TABLES_DIR = os.path.join(OUTPUT_DIR, "tables")

RANDOM_STATE = 42
TEST_SIZE = 0.3
ADULT_AGE_MIN = 20

FEATURE_GROUPS = {
    "demographics_only": [
        "age",
        "sex",
        "race_ethnicity",
        "education",
        "income_ratio",
    ],
    "primary_screening": [
        "age",
        "sex",
        "race_ethnicity",
        "education",
        "income_ratio",
        "weight_kg",
        "height_cm",
        "bmi",
    ],
    "enhanced_screening": [
        "age",
        "sex",
        "race_ethnicity",
        "education",
        "income_ratio",
        "weight_kg",
        "height_cm",
        "bmi",
        "waist_cm",
        "sbp_mean",
        "dbp_mean",
    ],
    "refined_clinical": [
        "age",
        "sex",
        "race_ethnicity",
        "education",
        "income_ratio",
        "weight_kg",
        "height_cm",
        "bmi",
        "waist_cm",
        "sbp_mean",
        "dbp_mean",
        "triglycerides",
        "hdl_cholesterol",
        "fasting_glucose",
    ],
}

EXPERIMENT_LABELS = {
    "demographics_only": "Demographics Only",
    "primary_screening": "Stage 1 Primary Screening",
    "enhanced_screening": "Enhanced Screening",
    "refined_clinical": "Stage 2 Refined Clinical Assessment",
}

STAGE_FRAMEWORK_EXPERIMENTS = [
    "primary_screening",
    "refined_clinical",
]

PROGRESSIVE_COMPARISON_EXPERIMENTS = [
    "demographics_only",
    "primary_screening",
    "enhanced_screening",
    "refined_clinical",
]

MODULE_FILE_CANDIDATES = {
    "demographics": ["P_DEMO", "DEMO"],
    "body_measures": ["P_BMX", "BMX"],
    "blood_pressure": ["P_BPXO", "BPXO", "BPX"],
    "triglycerides": ["P_TRIGLY", "TRIGLY"],
    "hdl": ["P_HDL", "HDL"],
    "glucose": ["P_GLU", "GLU"],
    "smoking": ["P_SMQ", "SMQ"],
    "alcohol": ["P_ALQ", "ALQ"],
    "physical_activity": ["P_PAQ", "PAQ"],
}

REQUIRED_MODULES = [
    "demographics",
    "body_measures",
    "blood_pressure",
    "triglycerides",
    "hdl",
    "glucose",
]

OPTIONAL_MODULES = [
    "smoking",
    "alcohol",
    "physical_activity",
]

MODULE_VARIABLES = {
    "demographics": {
        "SEQN": "seqn",
        "RIDAGEYR": "age",
        "RIAGENDR": "sex",
        "RIDRETH3": "race_ethnicity",
        "DMDEDUC2": "education",
        "INDFMPIR": "income_ratio",
    },
    "body_measures": {
        "SEQN": "seqn",
        "BMXWT": "weight_kg",
        "BMXHT": "height_cm",
        "BMXBMI": "bmi",
        "BMXWAIST": "waist_cm",
    },
    "blood_pressure": {
        "SEQN": "seqn",
        "BPXOSY1": "sbp_1",
        "BPXOSY2": "sbp_2",
        "BPXOSY3": "sbp_3",
        "BPXOSY4": "sbp_4",
        "BPXODI1": "dbp_1",
        "BPXODI2": "dbp_2",
        "BPXODI3": "dbp_3",
        "BPXODI4": "dbp_4",
        "BPXSY1": "sbp_1",
        "BPXSY2": "sbp_2",
        "BPXSY3": "sbp_3",
        "BPXSY4": "sbp_4",
        "BPXDI1": "dbp_1",
        "BPXDI2": "dbp_2",
        "BPXDI3": "dbp_3",
        "BPXDI4": "dbp_4",
    },
    "triglycerides": {
        "SEQN": "seqn",
        "LBXTR": "triglycerides",
        "LBDTRSI": "triglycerides_si",
    },
    "hdl": {
        "SEQN": "seqn",
        "LBDHDD": "hdl_cholesterol",
        "LBDHDDSI": "hdl_cholesterol_si",
    },
    "glucose": {
        "SEQN": "seqn",
        "LBXGLU": "fasting_glucose",
        "LBDGLUSI": "fasting_glucose_si",
    },
    "smoking": {
        "SEQN": "seqn",
        "SMQ020": "smoked_100_cigarettes",
        "SMD641": "smoking_frequency",
    },
    "alcohol": {
        "SEQN": "seqn",
        "ALQ111": "had_12_alcohol_drinks_1y",
        "ALQ121": "drinking_frequency",
    },
    "physical_activity": {
        "SEQN": "seqn",
        "PAQ650": "vigorous_activity",
        "PAQ665": "moderate_activity",
    },
}

METABOLIC_SYNDROME_RULES = {
    "waist_male_cm": 102.0,
    "waist_female_cm": 88.0,
    "triglycerides_mg_dl": 150.0,
    "hdl_male_mg_dl": 40.0,
    "hdl_female_mg_dl": 50.0,
    "sbp_mmhg": 130.0,
    "dbp_mmhg": 85.0,
    "fasting_glucose_mg_dl": 100.0,
    "minimum_positive_components": 3,
}
