import json
from pathlib import Path
import joblib
import pandas as pd
from typing import Dict, Any, List
from fastapi import HTTPException

from .settings import settings

MODEL_DIR = Path(settings.MODEL_DIR)
MODEL_PATH = MODEL_DIR / "model.pkl"
META_PATH = MODEL_DIR / "metadata.json"

_model = None
_meta = None


def _ensure_artifacts():
    if not MODEL_PATH.exists() or not META_PATH.exists():
        raise HTTPException(status_code=503, detail="Model artifacts not found. Train the model first.")


def load_artifacts():
    global _model, _meta
    _ensure_artifacts()
    if _model is None:
        _model = joblib.load(MODEL_PATH)
    if _meta is None:
        with open(META_PATH, "r", encoding="utf-8") as f:
            _meta = json.load(f)
    return _model, _meta


def predict_one(features: Dict[str, Any]) -> Dict[str, Any]:
    """
    Accepts a dict matching the training columns.
    The pipeline handles preprocessing (imputation, encoding, scaling).
    """
    model, meta = load_artifacts()
    expected_cols: List[str] = meta.get("feature_names", [])
    row = {col: features.get(col, None) for col in expected_cols}
    X = pd.DataFrame([row], columns=expected_cols)
    proba = model.predict_proba(X)[0]
    classes = model.classes_
    probs = {str(cls): float(p) for cls, p in zip(classes, proba)}
    pred_idx = int(proba.argmax())
    return {"predicted_class": str(classes[pred_idx]), "probabilities": probs}


def metrics() -> Dict[str, Any]:
    _, meta = load_artifacts()
    return meta
