"""
Train a multi-class classifier for obesity categories with robust preprocessing.

- Numeric pipeline: SimpleImputer(median) + StandardScaler
- Categorical pipeline: SimpleImputer(most_frequent) + OneHotEncoder(sparse_output=False)
- Model: LogisticRegression (multiclass), sensible defaults for scikit-learn >= 1.2
- Saves artifacts to ./model: model.pkl and metadata.json

Usage:
    # default dataset path (env DATASET_PATH or ./data/ObesityDataSet_raw_and_data_sinthetic.csv)
    python train_model.py

    # or explicit path
    python train_model.py path/to/ObesityDataSet_raw_and_data_sinthetic.csv
"""

import os
import sys
import json
from pathlib import Path
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.linear_model import LogisticRegression


# ----------------------------- Config -----------------------------
DATASET_PATH = os.getenv(
    "DATASET_PATH",
    "data/ObesityDataSet_raw_and_data_sinthetic.csv"
)

MODEL_DIR = Path("model")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "model.pkl"
META_PATH = MODEL_DIR / "metadata.json"

# You can tweak these without changing code, via env vars if you want
RANDOM_STATE = int(os.getenv("RANDOM_STATE", "42"))
TEST_SIZE = float(os.getenv("TEST_SIZE", "0.2"))
MAX_ITER = int(os.getenv("MAX_ITER", "3000"))  # increase to reduce convergence warnings
CLASS_WEIGHT = os.getenv("CLASS_WEIGHT", "").strip().lower()  # "", "balanced"
SOLVER = os.getenv("SOLVER", "lbfgs")  # "lbfgs" | "newton-cg" | "saga"...


# --------------------------- Training ----------------------------
def main():
    # Resolve dataset path from CLI or env
    path = sys.argv[1] if len(sys.argv) > 1 else DATASET_PATH
    df = pd.read_csv(path)

    # Target column in this dataset
    target_col = "NObeyesdad" if "NObeyesdad" in df.columns else None
    if target_col is None:
        raise SystemExit("❌ Could not find target column 'NObeyesdad' in dataset.")

    # Basic clean: ensure target has no NA
    df = df.dropna(subset=[target_col]).copy()

    # Split features / target
    feature_cols = [c for c in df.columns if c != target_col]
    X = df[feature_cols].copy()
    y = df[target_col].astype(str)

    # Quick numeric/categorical split (tries to coerce non-numeric columns)
    numeric_cols, cat_cols = [], []
    for c in feature_cols:
        if pd.api.types.is_numeric_dtype(X[c]):
            numeric_cols.append(c)
        else:
            # try coercion to numeric if the column is actually numeric but typed as object
            try:
                pd.to_numeric(X[c], errors="raise")
                numeric_cols.append(c)
            except Exception:
                cat_cols.append(c)

    # Train/validation split (stratified)
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    # Preprocessing pipelines
    num_pipe = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="median")),
            ("scale", StandardScaler(with_mean=False)),
        ]
    )

    cat_pipe = Pipeline(
        steps=[
            ("impute", SimpleImputer(strategy="most_frequent")),
            # scikit-learn >= 1.2 uses 'sparse_output' instead of deprecated 'sparse'
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )

    preproc = ColumnTransformer(
        transformers=[
            ("num", num_pipe, numeric_cols),
            ("cat", cat_pipe, cat_cols),
        ],
        remainder="drop",
        sparse_threshold=0.0,
    )

    # Logistic Regression configuration
    lr_kwargs = dict(max_iter=MAX_ITER, solver=SOLVER)
    if CLASS_WEIGHT == "balanced":
        lr_kwargs["class_weight"] = "balanced"

    clf = LogisticRegression(**lr_kwargs)

    pipe = Pipeline(steps=[("pre", preproc), ("clf", clf)])

    # Fit
    pipe.fit(X_train, y_train)

    # Evaluate
    pred = pipe.predict(X_val)
    acc = accuracy_score(y_val, pred)
    macro_f1 = f1_score(y_val, pred, average="macro")
    report = classification_report(y_val, pred, output_dict=True)

    # Save artifacts
    joblib.dump(pipe, MODEL_PATH)

    meta = {
        "model_name": "LogReg+Impute+OHE+Scaler",
        "trained_at": pd.Timestamp.utcnow().isoformat(),
        "classes": list(pipe.classes_),
        "feature_names": feature_cols,
        "numeric_cols": numeric_cols,
        "categorical_cols": cat_cols,
        "metrics": {
            "val_accuracy": float(acc),
            "val_macro_f1": float(macro_f1),
            "report": report,
        },
        "config": {
            "random_state": RANDOM_STATE,
            "test_size": TEST_SIZE,
            "max_iter": MAX_ITER,
            "solver": SOLVER,
            "class_weight": CLASS_WEIGHT or None,
        },
    }

    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    # Console summary
    print(f"Saved: {MODEL_PATH} {META_PATH}")
    print(f"Val accuracy: {acc:.6f}  Macro F1: {macro_f1:.6f}")
    print(f"Classes: {meta['classes']}")
    print("Numeric cols:", len(numeric_cols), "Categorical cols:", len(cat_cols))


if __name__ == "__main__":
    main()
