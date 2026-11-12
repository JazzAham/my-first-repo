# train_model.py
# Trains a Logistic Regression pipeline for heart-disease prediction and saves heart_model.pkl.
# Designed to handle CSVs with headers like:
#  'age', 'sex ', 'chest pain type', 'resting blood pressure', 'serum cholestoral',
#  'fasting blood sugar', 'resting electrocardiographic results', 'max heart rate',
#  'exercise induced angina', 'oldpeak', 'st segment', 'major vessels', 'thal', 'heart disease'

import argparse
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional, List, Tuple

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, roc_auc_score


# -------------------- small utilities --------------------
def _norm(s: str) -> str:
    """lowercase, strip, collapse inner spaces"""
    return " ".join(str(s).lower().strip().split())


def find_csv(path: Optional[str]) -> Path:
    if path:
        p = Path(path)
        if not p.exists():
            raise FileNotFoundError(f"--data not found: {p}")
        return p
    for p in [Path("dataset_heart.csv"), Path("heart.csv"), Path("data/heart.csv")]:
        if p.exists():
            return p
    raise FileNotFoundError("Put your file as dataset_heart.csv / heart.csv (or pass --data <path>).")


YES = {"y", "yes", "true", "1", "disease", "present", "positive", "pos"}
NO  = {"n", "no", "false", "0", "none", "absent", "negative", "neg"}


def to_binary(s: pd.Series) -> pd.Series:
    """Make a binary target from various encodings."""
    if s.dtype.kind in "biuf":
        u = set(pd.Series(s.dropna()).astype(int).unique())
        if u.issubset({0, 1}):
            return s.astype(int)
        if u.issubset({0, 1, 2, 3, 4}):
            # UCI 'num' label 0..4 → >0 as disease
            return (s.astype(int) > 0).astype(int)
        return (s >= s.median()).astype(int)
    low = s.astype(str).str.lower().str.strip()
    return low.map(lambda v: 1 if v in YES else (0 if v in NO else np.nan)).fillna(0).astype(int)


def detect_target(df: pd.DataFrame, explicit: Optional[str]) -> str:
    if explicit:
        # accept exact or normalized match
        if explicit in df.columns:
            return explicit
        normmap = {_norm(c): c for c in df.columns}
        k = _norm(explicit)
        if k in normmap:
            return normmap[k]
    for cand in ["heart disease", "heart_disease", "target", "output", "num",
                 "label", "disease", "class", "outcome"]:
        if cand in df.columns:
            return cand
    raise ValueError('Target column not found. Pass --target "heart disease" (exact name in your file).')


# -------------------- normalization --------------------
def normalize_headers(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [_norm(c) for c in out.columns]
    return out


def normalize_columns(df: pd.DataFrame, target_col: str) -> Tuple[pd.DataFrame, np.ndarray, List[str]]:
    """
    Map your dataset headers to the model features the app uses:
      age, sex, cp, trestbps, chol_mg_dL, restecg, thalach, exang, slope, ca
    """
    df = normalize_headers(df)

    # alias mapping for your headers (and common variants)
    alias = {
        "age": "age",
        "sex": "sex",
        "sex ": "sex",                              # trailing space variant
        "chest pain type": "cp",
        "trestbps": "trestbps",
        "resting blood pressure": "trestbps",
        "resting electrocardiographic results": "restecg",
        "restecg": "restecg",
        "max heart rate": "thalach",
        "thalach": "thalach",
        "exercise induced angina": "exang",
        "exang": "exang",
        "st segment": "slope",
        "st slope": "slope",
        "slope": "slope",
        "major vessels": "ca",
        "ca": "ca",
        # cholesterol variants
        "chol": "chol_mg_dL",
        "chol_mg_dl": "chol_mg_dL",
        "serum cholesterol": "chol_mg_dL",
        "serum cholestoral": "chol_mg_dL",          # <-- your file’s spelling
    }

    mapped = {}
    for c in df.columns:
        mapped[alias.get(c, c)] = df[c]
    df = pd.DataFrame(mapped)

    # if cholesterol still not present, try a fuzzy catch-all
    if "chol_mg_dL" not in df.columns:
        candidates = [c for c in df.columns if "chol" in c or "cholest" in c]
        if candidates:
            df.rename(columns={candidates[0]: "chol_mg_dL"}, inplace=True)

    # encode categoricals if present as strings
    if "sex" in df.columns and df["sex"].dtype == "object":
        df["sex"] = df["sex"].astype(str).str.lower().str.strip().map(
            {"m": 1, "male": 1, "f": 0, "female": 0}
        ).fillna(0).astype(int)

    if "cp" in df.columns and df["cp"].dtype == "object":
        cp_map = {
            "ta": 0, "typical angina": 0,
            "ata": 1, "atypical angina": 1,
            "nap": 2, "non-anginal pain": 2,
            "asy": 3, "asymptomatic": 3
        }
        df["cp"] = df["cp"].astype(str).str.lower().str.strip().map(cp_map).fillna(0).astype(int)

    if "restecg" in df.columns and df["restecg"].dtype == "object":
        ecg_map = {"normal": 0, "st": 1, "lvh": 2}
        df["restecg"] = df["restecg"].astype(str).str.lower().str.strip().map(ecg_map).fillna(0).astype(int)

    if "slope" in df.columns and df["slope"].dtype == "object":
        slope_map = {"up": 0, "flat": 1, "down": 2}
        df["slope"] = df["slope"].astype(str).str.lower().str.strip().map(slope_map).fillna(1).astype(int)

    if "exang" in df.columns and df["exang"].dtype == "object":
        low = df["exang"].astype(str).str.lower().str.strip()
        df["exang"] = low.map({"y": 1, "yes": 1, "1": 1, "n": 0, "no": 0, "0": 0}).fillna(0).astype(int)

    # ensure numeric types
    for c in ["age", "trestbps", "chol_mg_dL", "thalach", "ca"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "ca" not in df.columns:
        df["ca"] = 0

    FEATURES = ["age", "sex", "cp", "trestbps", "chol_mg_dL",
                "restecg", "thalach", "exang", "slope", "ca"]
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns after normalization: {missing}")

    y = to_binary(df[target_col]).values
    X = df[FEATURES].copy()
    return X, y, FEATURES


# -------------------- ML pipeline --------------------
def build_pipeline(features: List[str]) -> Pipeline:
    cont = ["age", "trestbps", "chol_mg_dL", "thalach"]
    other = [c for c in features if c not in cont]
    pre = ColumnTransformer(
        transformers=[
            ("cont", Pipeline(steps=[
                ("imp", SimpleImputer(strategy="median")),
                ("sc", StandardScaler())
            ]), cont),
            ("other", Pipeline(steps=[
                ("imp", SimpleImputer(strategy="most_frequent"))
            ]), other),
        ],
        remainder="drop"
    )
    model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    return Pipeline([("pre", pre), ("clf", model)])


# -------------------- main --------------------
def main():
    ap = argparse.ArgumentParser(description="Train heart disease prediction model and save heart_model.pkl")
    ap.add_argument("--data", type=str, default=None, help="CSV path (e.g., dataset_heart.csv)")
    ap.add_argument("--target", type=str, default=None, help='Target column (e.g., "heart disease")')
    args = ap.parse_args()

    csv_path = find_csv(args.data)
    df_raw = pd.read_csv(csv_path, sep=None, engine="python")
    df = normalize_headers(df_raw)

    target_col = detect_target(df, args.target)
    print(f"Using dataset: {csv_path}")
    print("Detected columns:", list(df.columns))
    print("Target column:", target_col)

    X, y, FEATURES = normalize_columns(df, target_col)
    pipe = build_pipeline(FEATURES)

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    pipe.fit(Xtr, ytr)

    yprob = pipe.predict_proba(Xte)[:, 1]
    yhat = (yprob >= 0.5).astype(int)
    acc = accuracy_score(yte, yhat)
    auc = roc_auc_score(yte, yprob)

    print("\nModel: LogisticRegression (balanced)")
    print(f"Features: {FEATURES}")
    print(f"Test Accuracy: {acc:.3f} | ROC AUC: {auc:.3f}")

    joblib.dump(pipe, "heart_model.pkl")
    print("Saved → heart_model.pkl")


if __name__ == "__main__":
    main()