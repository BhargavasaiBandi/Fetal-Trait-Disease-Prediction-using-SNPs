def encode_genotype_value(value, snp_id):
    """
    Encodes a genotype value (string or int) for a given SNP.
    If already int/float, returns clipped value. If string, encodes as 0/1/2.
    """
    if pd.isnull(value):
        return 1
    if isinstance(value, (int, float, np.integer, np.floating)):
        return int(np.clip(value, 0, 2))
    value = str(value).strip().upper().replace("/", "").replace("|", "")
    if value in ("AA", "CC", "GG", "TT"):  # Homozygous ref
        return 0
    if value in ("AG", "GA", "CT", "TC", "AC", "CA", "GT", "TG", "AT", "TA", "GC", "CG"):  # Heterozygous
        return 1
    if value in ("GG", "TT", "CC", "AA"):  # Homozygous alt (already handled above)
        return 2
    # Fallback: try to count alt alleles
    ref = SNP_INFO[snp_id]["ref"]
    alt = SNP_INFO[snp_id]["alt"]
    dosage = (value[0] == alt) + (value[1] == alt) if len(value) == 2 else 1
    return int(np.clip(dosage, 0, 2))

def load_and_encode_csv(file_path):
    """
    Loads a parental CSV and encodes all SNP columns to 0/1/2.
    Returns a DataFrame with only TARGET_SNPS columns, all values encoded.
    """
    df = pd.read_csv(file_path)
    missing_cols = [snp for snp in TARGET_SNPS if snp not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing SNP columns in {file_path}: {missing_cols}")
    # Only keep TARGET_SNPS columns
    df = df[TARGET_SNPS].copy()
    for snp in TARGET_SNPS:
        df[snp] = df[snp].apply(lambda v: encode_genotype_value(v, snp))
    df = df.fillna(1)
    return df

def combine_parents(father_row, mother_row):
    """
    For each SNP, combine as child_value = round((father_value + mother_value) / 2)
    Returns a dict of combined SNPs.
    """
    return {snp: int(round((father_row[snp] + mother_row[snp]) / 2)) for snp in TARGET_SNPS}

def generate_fetus_dataset(father_df, mother_df):
    """
    Given two encoded DataFrames (father, mother), returns a DataFrame of combined fetal SNPs.
    Assumes both have the same number/order of rows.
    """
    if len(father_df) != len(mother_df):
        raise ValueError("Father and mother files must have the same number of rows (samples)")
    fetus_rows = [combine_parents(f_row, m_row) for f_row, m_row in zip(father_df.to_dict(orient="records"), mother_df.to_dict(orient="records"))]
    return pd.DataFrame(fetus_rows)

def load_parents_and_generate_fetus(father_path, mother_path):
    """
    Loads, encodes, and combines father and mother CSVs to produce fetal SNP DataFrame.
    Returns: fetus_df (DataFrame)
    """
    father_df = load_and_encode_csv(father_path)
    mother_df = load_and_encode_csv(mother_path)
    fetus_df = generate_fetus_dataset(father_df, mother_df)
    return fetus_df

# """
# GenoScan — ML Training Module (XGBoost only, improved)
# Models: Random Forest + XGBoost (no ExtraTrees fallback)
# Data: 3000 synthetic samples with GWAS-based OR weights.
# """

# import numpy as np
# import pandas as pd
# import joblib
# import json
# import os
# import warnings
# warnings.filterwarnings("ignore")

# from sklearn.ensemble import RandomForestClassifier
# from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
# from sklearn.metrics import (
#     accuracy_score, precision_score, recall_score,
#     f1_score, roc_auc_score, confusion_matrix
# )
# from sklearn.preprocessing import label_binarize
# from xgboost import XGBClassifier

# MODEL_DIR    = os.path.dirname(os.path.abspath(__file__))
# METRICS_FILE = "metrics.json"

# MODEL_FILES = {
#     "rf":  "random_forest.pkl",
#     "xgb": "xgboost.pkl"
# }

# # --- SNP DATA ---
# SNP_INFO = {
#     "rs334":      {"gene": "HBB",     "trait": "Sickle Cell Disease",      "category": "Disease", "ref": "A", "alt": "T", "or_weight": 4.0},
#     "rs4988235":  {"gene": "LCT",     "trait": "Lactose Tolerance",         "category": "Trait",   "ref": "C", "alt": "T", "or_weight": 2.5},
#     "rs12913832": {"gene": "HERC2",   "trait": "Eye Color",                 "category": "Trait",   "ref": "A", "alt": "G", "or_weight": 1.2},
#     "rs1805007":  {"gene": "MC1R",    "trait": "Hair Color",                "category": "Trait",   "ref": "C", "alt": "T", "or_weight": 1.5},
#     "rs1426654":  {"gene": "SLC24A5", "trait": "Skin Pigmentation",         "category": "Trait",   "ref": "G", "alt": "A", "or_weight": 1.3},
#     "rs9939609":  {"gene": "FTO",     "trait": "Obesity Risk",              "category": "Disease", "ref": "T", "alt": "A", "or_weight": 1.4},
#     "rs7412":     {"gene": "APOE",    "trait": "Alzheimer Risk",            "category": "Disease", "ref": "C", "alt": "T", "or_weight": 0.6},
#     "rs429358":   {"gene": "APOE",    "trait": "Alzheimer Risk",            "category": "Disease", "ref": "T", "alt": "C", "or_weight": 3.5},
#     "rs1801133":  {"gene": "MTHFR",   "trait": "Vitamin Deficiency",        "category": "Disease", "ref": "C", "alt": "T", "or_weight": 1.2},
#     "rs662799":   {"gene": "APOA5",   "trait": "Triglycerides",             "category": "Disease", "ref": "T", "alt": "C", "or_weight": 1.8},
#     "rs7903146":  {"gene": "TCF7L2",  "trait": "Type 2 Diabetes Risk",      "category": "Disease", "ref": "C", "alt": "T", "or_weight": 1.4},
#     "rs16969968": {"gene": "CHRNA5",  "trait": "Nicotine Dependence Risk",  "category": "Disease", "ref": "G", "alt": "A", "or_weight": 1.3},
#     "rs738409":   {"gene": "PNPLA3",  "trait": "Fatty Liver Disease Risk",  "category": "Disease", "ref": "C", "alt": "G", "or_weight": 1.6},
#     "rs10455872": {"gene": "LPA",     "trait": "Cardiovascular Risk",       "category": "Disease", "ref": "A", "alt": "G", "or_weight": 1.5},
#     "rs671":      {"gene": "ALDH2",   "trait": "Alcohol Metabolism",         "category": "Trait",   "ref": "G", "alt": "A", "or_weight": 1.2},
# }

# TARGET_SNPS  = list(SNP_INFO.keys())   # 15 SNPs
# RISK_LABELS  = {0: "low_risk", 1: "moderate_risk", 2: "high_risk"}

# # --- GENOTYPE ENCODING ---
# def encode_genotype(genotype, snp_id):
#     if not genotype or not isinstance(genotype, str):
#         return 1
#     gt = genotype.strip().upper().replace("/", "").replace("|", "")
#     if len(gt) != 2:
#         return 1
#     a1, a2 = gt[0], gt[1]
#     ref    = SNP_INFO[snp_id]["ref"]
#     alt    = SNP_INFO[snp_id]["alt"]
#     dosage = (a1 == alt) + (a2 == alt)
#     return int(np.clip(dosage, 0, 2))

# # --- RISK SCORE ---
# def compute_risk_score(sample):
#     score = 0.0
#     for i, snp in enumerate(TARGET_SNPS):
#         dosage = sample[i]
#         weight = SNP_INFO[snp]["or_weight"]
#         score += dosage * np.log(weight)
#     return score

# # --- METRICS ---
# def compute_metrics(model, X_test, y_test, X_all, y_all):
#     y_pred = model.predict(X_test)
#     y_prob = model.predict_proba(X_test)
#     y_bin  = label_binarize(y_test, classes=[0, 1, 2])
#     try:
#         roc = roc_auc_score(y_bin, y_prob, multi_class="ovr")
#     except Exception:
#         roc = float("nan")
#     cv = cross_val_score(
#         model, X_all, y_all,
#         cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
#         scoring="accuracy")
#     return {
#         "accuracy":           float(accuracy_score(y_test, y_pred)),
#         "precision":          float(precision_score(y_test, y_pred, average="weighted")),
#         "recall":             float(recall_score(y_test, y_pred, average="weighted")),
#         "f1":                 float(f1_score(y_test, y_pred, average="weighted")),
#         "roc_auc":            float(roc),
#         "cv_mean":            float(cv.mean()),
#         "cv_std":             float(cv.std()),
#         "confusion_matrix":   confusion_matrix(y_test, y_pred).tolist(),
#         "feature_importance": model.feature_importances_.tolist(),
#     }

# # --- REAL DATASET LOADING (HYBRID) ---
# def load_real_dataset(file_path):
#     """
#     Loads SNP data from a CSV file. Columns must match TARGET_SNPS. Each SNP column contains encoded values (0,1,2).
#     Missing values are replaced with 1 (heterozygous default).
#     Labels are generated using compute_risk_score() and percentile thresholds.
#     Returns: X, y, low, high
#     """
#     df = pd.read_csv(file_path)
#     # Ensure all TARGET_SNPS columns exist
#     missing_cols = [snp for snp in TARGET_SNPS if snp not in df.columns]
#     if missing_cols:
#         raise ValueError(f"Missing SNP columns in dataset: {missing_cols}")
#     # Select only TARGET_SNPS columns, fill missing with 1
#     X = df[TARGET_SNPS].fillna(1).astype(float).values
#     # Clip values to [0,2]
#     X = np.clip(X, 0, 2)
#     # Compute risk scores
#     scores = np.array([compute_risk_score(x) for x in X])
#     low = np.percentile(scores, 33)
#     high = np.percentile(scores, 66)
#     y = []
#     for s in scores:
#         if s < low:
#             y.append(0)
#         elif s < high:
#             y.append(1)
#         else:
#             y.append(2)
#     return X, np.array(y), low, high

# # --- TRAIN MODELS ---
# def train_all_models(progress_callback=None):
#     def log(m):
#         if progress_callback: progress_callback(m)
#         else: print(m)

#     os.makedirs(MODEL_DIR, exist_ok=True)

#     log("Loading real/hybrid SNP dataset")
#     X, y, low, high = load_real_dataset("dataset.csv")
#     X_train, X_test, y_train, y_test = train_test_split(
#         X, y, test_size=0.2, random_state=42, stratify=y)

#     metrics = {}

#     log("Training Random Forest")
#     rf = RandomForestClassifier(
#         n_estimators=300, max_depth=12, random_state=42, n_jobs=-1)
#     rf.fit(X_train, y_train)
#     metrics["rf"] = compute_metrics(rf, X_test, y_test, X, y)
#     metrics["rf"]["name"] = "Random Forest"
#     joblib.dump(rf, os.path.join(MODEL_DIR, MODEL_FILES["rf"]))
#     log("Random Forest trained")

#     log("Training XGBoost")
#     xgb = XGBClassifier(
#         n_estimators=300, max_depth=8, learning_rate=0.05,
#         subsample=0.8, colsample_bytree=0.8,
#         eval_metric="mlogloss", random_state=42, n_jobs=-1)
#     xgb.fit(X_train, y_train)
#     metrics["xgb"] = compute_metrics(xgb, X_test, y_test, X, y)
#     metrics["xgb"]["name"] = "XGBoost"
#     joblib.dump(xgb, os.path.join(MODEL_DIR, MODEL_FILES["xgb"]))
#     log("XGBoost trained")

#     metrics["dataset"] = {
#         "n_samples":      len(X),
#         "source":         "Hybrid/Real SNP Dataset",
#         "snp_names":      TARGET_SNPS,
#         "low_threshold":  float(low),
#         "high_threshold": float(high),
#         "distribution": {
#             "low_risk":      int(np.sum(y == 0)),
#             "moderate_risk": int(np.sum(y == 1)),
#             "high_risk":     int(np.sum(y == 2)),
#         },
#     }

#     with open(os.path.join(MODEL_DIR, METRICS_FILE), "w") as f:
#         json.dump(metrics, f, indent=2)

#     return metrics

# # --- UTILITIES ---
# def models_exist():
#     return all(
#         os.path.exists(os.path.join(MODEL_DIR, f))
#         for f in MODEL_FILES.values()
#     )

# def load_metrics():
#     path = os.path.join(MODEL_DIR, METRICS_FILE)
#     if os.path.exists(path):
#         with open(path) as f:
#             return json.load(f)
#     return {}

# def get_snp_panel():
#     rows = []
#     for snp in TARGET_SNPS:
#         info = SNP_INFO[snp]
#         rows.append({
#             "SNP ID":           snp,
#             "Gene":             info["gene"],
#             "Associated Trait": info["trait"],
#             "Category":         info["category"],
#             "Ref Allele":       info["ref"],
#             "Alt Allele":       info["alt"],
#             "OR Weight":        info["or_weight"],
#         })
#     return pd.DataFrame(rows)

# def load_data_source_info():
#     metrics = load_metrics()
#     return metrics.get("dataset", {
#         "n_samples":    3000,
#         "source":       "Hybrid/Real SNP Dataset",
#         "snp_names":    TARGET_SNPS,
#         "distribution": {},
#     })

# # --- CLI TRAIN ---
# if __name__ == "__main__":
#     def cb(x): print(x)
#     print("Training GenoScan ML models")
#     m = train_all_models(progress_callback=cb)
#     print("Random Forest accuracy:", m["rf"]["accuracy"])
#     print("XGBoost accuracy:",       m["xgb"]["accuracy"])


import numpy as np
import pandas as pd
import joblib
import json
import os
import warnings
warnings.filterwarnings("ignore")

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix
)
from sklearn.preprocessing import label_binarize
from xgboost import XGBClassifier

MODEL_DIR    = os.path.dirname(os.path.abspath(__file__))
METRICS_FILE = "metrics.json"

MODEL_FILES = {
    "rf":  "random_forest.pkl",
    "xgb": "xgboost.pkl"
}

# --- SNP DATA ---
SNP_INFO = {
    "rs334":      {"gene": "HBB",     "trait": "Sickle Cell Disease",      "category": "Disease", "ref": "A", "alt": "T", "or_weight": 4.0},
    "rs4988235":  {"gene": "LCT",     "trait": "Lactose Tolerance",         "category": "Trait",   "ref": "C", "alt": "T", "or_weight": 2.5},
    "rs12913832": {"gene": "HERC2",   "trait": "Eye Color",                 "category": "Trait",   "ref": "A", "alt": "G", "or_weight": 1.2},
    "rs1805007":  {"gene": "MC1R",    "trait": "Hair Color",                "category": "Trait",   "ref": "C", "alt": "T", "or_weight": 1.5},
    "rs1426654":  {"gene": "SLC24A5", "trait": "Skin Pigmentation",         "category": "Trait",   "ref": "G", "alt": "A", "or_weight": 1.3},
    "rs9939609":  {"gene": "FTO",     "trait": "Obesity Risk",              "category": "Disease", "ref": "T", "alt": "A", "or_weight": 1.4},
    "rs7412":     {"gene": "APOE",    "trait": "Alzheimer Risk",            "category": "Disease", "ref": "C", "alt": "T", "or_weight": 0.6},
    "rs429358":   {"gene": "APOE",    "trait": "Alzheimer Risk",            "category": "Disease", "ref": "T", "alt": "C", "or_weight": 3.5},
    "rs1801133":  {"gene": "MTHFR",   "trait": "Vitamin Deficiency",        "category": "Disease", "ref": "C", "alt": "T", "or_weight": 1.2},
    "rs662799":   {"gene": "APOA5",   "trait": "Triglycerides",             "category": "Disease", "ref": "T", "alt": "C", "or_weight": 1.8},
    "rs7903146":  {"gene": "TCF7L2",  "trait": "Type 2 Diabetes Risk",      "category": "Disease", "ref": "C", "alt": "T", "or_weight": 1.4},
    "rs16969968": {"gene": "CHRNA5",  "trait": "Nicotine Dependence Risk",  "category": "Disease", "ref": "G", "alt": "A", "or_weight": 1.3},
    "rs738409":   {"gene": "PNPLA3",  "trait": "Fatty Liver Disease Risk",  "category": "Disease", "ref": "C", "alt": "G", "or_weight": 1.6},
    "rs10455872": {"gene": "LPA",     "trait": "Cardiovascular Risk",       "category": "Disease", "ref": "A", "alt": "G", "or_weight": 1.5},
    "rs671":      {"gene": "ALDH2",   "trait": "Alcohol Metabolism",         "category": "Trait",   "ref": "G", "alt": "A", "or_weight": 1.2},
}

TARGET_SNPS  = list(SNP_INFO.keys())   # 15 SNPs
RISK_LABELS  = {0: "low_risk", 1: "moderate_risk", 2: "high_risk"}

# --- GENOTYPE ENCODING ---
def encode_genotype(genotype, snp_id):
    if not genotype or not isinstance(genotype, str):
        return 1
    gt = genotype.strip().upper().replace("/", "").replace("|", "")
    if len(gt) != 2:
        return 1
    a1, a2 = gt[0], gt[1]
    ref    = SNP_INFO[snp_id]["ref"]
    alt    = SNP_INFO[snp_id]["alt"]
    dosage = (a1 == alt) + (a2 == alt)
    return int(np.clip(dosage, 0, 2))

# --- RISK SCORE ---
def compute_risk_score(sample):
    score = 0.0
    for i, snp in enumerate(TARGET_SNPS):
        dosage = sample[i]
        weight = SNP_INFO[snp]["or_weight"]
        score += dosage * np.log(weight)
    return score

# --- METRICS ---
def compute_metrics(model, X_test, y_test, X_all, y_all):
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)
    y_bin  = label_binarize(y_test, classes=[0, 1, 2])
    try:
        roc = roc_auc_score(y_bin, y_prob, multi_class="ovr")
    except Exception:
        roc = float("nan")
    cv = cross_val_score(
        model, X_all, y_all,
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=42),
        scoring="accuracy")
    return {
        "accuracy":           float(accuracy_score(y_test, y_pred)),
        "precision":          float(precision_score(y_test, y_pred, average="weighted")),
        "recall":             float(recall_score(y_test, y_pred, average="weighted")),
        "f1":                 float(f1_score(y_test, y_pred, average="weighted")),
        "roc_auc":            float(roc),
        "cv_mean":            float(cv.mean()),
        "cv_std":             float(cv.std()),
        "confusion_matrix":   confusion_matrix(y_test, y_pred).tolist(),
        "feature_importance": model.feature_importances_.tolist(),
    }

# --- REAL DATASET LOADING (HYBRID) ---
def load_real_dataset(file_path):
    """
    Loads SNP data from a CSV file. Columns must match TARGET_SNPS. Each SNP column contains encoded values (0,1,2).
    Missing values are replaced with 1 (heterozygous default).
    Labels are generated using compute_risk_score() and percentile thresholds.
    Returns: X, y, low, high
    """
    # For backward compatibility, allow file_path to be a tuple/list of two files (father, mother)
    if isinstance(file_path, (tuple, list)) and len(file_path) == 2:
        father_path, mother_path = file_path
        fetus_df = load_parents_and_generate_fetus(father_path, mother_path)
        df = fetus_df
    else:
        df = pd.read_csv(file_path)
        missing_cols = [snp for snp in TARGET_SNPS if snp not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing SNP columns in dataset: {missing_cols}")
        df = df[TARGET_SNPS].fillna(1)
        for snp in TARGET_SNPS:
            df[snp] = df[snp].apply(lambda v: encode_genotype_value(v, snp))
    X = df[TARGET_SNPS].fillna(1).astype(float).values
    X = np.clip(X, 0, 2)
    scores = np.array([compute_risk_score(x) for x in X])
    low = np.percentile(scores, 33)
    high = np.percentile(scores, 66)
    y = []
    for s in scores:
        if s < low:
            y.append(0)
        elif s < high:
            y.append(1)
        else:
            y.append(2)
    return X, np.array(y), low, high

# --- TRAIN MODELS ---
def train_all_models(progress_callback=None):
    def log(m):
        if progress_callback: progress_callback(m)
        else: print(m)

    os.makedirs(MODEL_DIR, exist_ok=True)

    log("Loading real/hybrid SNP dataset")
    X, y, low, high = load_real_dataset("dataset.csv")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    metrics = {}

    log("Training Random Forest")
    rf = RandomForestClassifier(
        n_estimators=300, max_depth=12, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    metrics["rf"] = compute_metrics(rf, X_test, y_test, X, y)
    metrics["rf"]["name"] = "Random Forest"
    joblib.dump(rf, os.path.join(MODEL_DIR, MODEL_FILES["rf"]))
    log("Random Forest trained")

    log("Training XGBoost")
    xgb = XGBClassifier(
        n_estimators=300, max_depth=8, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8,
        eval_metric="mlogloss", random_state=42, n_jobs=-1)
    xgb.fit(X_train, y_train)
    metrics["xgb"] = compute_metrics(xgb, X_test, y_test, X, y)
    metrics["xgb"]["name"] = "XGBoost"
    joblib.dump(xgb, os.path.join(MODEL_DIR, MODEL_FILES["xgb"]))
    log("XGBoost trained")

    metrics["dataset"] = {
        "n_samples":      len(X),
        "source":         "Hybrid/Real SNP Dataset",
        "snp_names":      TARGET_SNPS,
        "low_threshold":  float(low),
        "high_threshold": float(high),
        "distribution": {
            "low_risk":      int(np.sum(y == 0)),
            "moderate_risk": int(np.sum(y == 1)),
            "high_risk":     int(np.sum(y == 2)),
        },
    }

    with open(os.path.join(MODEL_DIR, METRICS_FILE), "w") as f:
        json.dump(metrics, f, indent=2)

    return metrics

# --- UTILITIES ---
def models_exist():
    return all(
        os.path.exists(os.path.join(MODEL_DIR, f))
        for f in MODEL_FILES.values()
    )

def load_metrics():
    path = os.path.join(MODEL_DIR, METRICS_FILE)
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

def get_snp_panel():
    rows = []
    for snp in TARGET_SNPS:
        info = SNP_INFO[snp]
        rows.append({
            "SNP ID":           snp,
            "Gene":             info["gene"],
            "Associated Trait": info["trait"],
            "Category":         info["category"],
            "Ref Allele":       info["ref"],
            "Alt Allele":       info["alt"],
            "OR Weight":        info["or_weight"],
        })
    return pd.DataFrame(rows)

def load_data_source_info():
    metrics = load_metrics()
    return metrics.get("dataset", {
        "n_samples":    3000,
        "source":       "Hybrid/Real SNP Dataset",
        "snp_names":    TARGET_SNPS,
        "distribution": {},
    })

# --- CLI TRAIN ---
if __name__ == "__main__":
    def cb(x): print(x)
    print("Training GenoScan ML models")
    m = train_all_models(progress_callback=cb)
    print("Random Forest accuracy:", m["rf"]["accuracy"])
    print("XGBoost accuracy:",       m["xgb"]["accuracy"])


# --- PREDICTION ---
def predict_risk(feature_vector, model_name="rf"):
    """
    Predict risk class and probabilities.
    Automatically aligns the feature vector length to whatever the
    saved model was trained with.
    """
    vec = np.array(feature_vector, dtype=float)
    vec[vec == -1] = 1
    vec = np.clip(vec, 0, 2)
    vec = vec.reshape(1, -1)

    model_path = os.path.join(MODEL_DIR, MODEL_FILES.get(model_name, "random_forest.pkl"))
    if not os.path.exists(model_path):
        raise Exception(f"Model not trained — file not found: {model_path}")
    model = joblib.load(model_path)

    # shape alignment
    try:
        expected = int(model.n_features_in_)
    except AttributeError:
        try:
            expected = int(model.get_booster().num_features())
        except Exception:
            expected = None

    if expected is not None:
        current = vec.shape[1]
        if current < expected:
            pad = np.ones((1, expected - current))
            vec = np.hstack([vec, pad])
        elif current > expected:
            vec = vec[:, :expected]

    pred = int(model.predict(vec)[0])
    prob = model.predict_proba(vec)[0]
    return pred, prob