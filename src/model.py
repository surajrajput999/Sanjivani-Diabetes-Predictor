"""Model loading + inference with safe error boundaries.

Authentic stats only: values are read from the pickled estimator at runtime.
No invented accuracy / precision / recall figures anywhere.
"""

from __future__ import annotations

import hashlib
import pickle
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

MODEL_PATH = Path(__file__).resolve().parent.parent / "diabetes_model.sav"

FEATURE_NAMES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]

# Model was pickled with scikit-learn 1.6.1 (observed via InconsistentVersionWarning).
TRAINED_SKLEARN_VERSION = "1.6.1"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@st.cache_resource(show_spinner="Loading screening model…")
def load_model():
    """Load the LogisticRegression estimator once per session with guards."""
    if not MODEL_PATH.exists():
        st.error(
            "Model file `diabetes_model.sav` was not found next to `app.py`. "
            "Restore the file and reload the page."
        )
        st.stop()
    try:
        with warnings.catch_warnings():
            # Surface only the sklearn version-drift warning; keep it visible
            # in Learn page instead of silencing everything.
            warnings.simplefilter("always")
            with open(MODEL_PATH, "rb") as f:
                model = pickle.load(f)
    except Exception as e:  # noqa: BLE001 - show actionable message
        st.error(f"Failed to load model: {e}")
        st.stop()

    # Integrity guards: correct estimator shape, not just "any pickle".
    if getattr(model, "n_features_in_", None) != len(FEATURE_NAMES):
        st.error(
            f"Model expects {getattr(model, 'n_features_in_', '?')} features, "
            f"but the app collects {len(FEATURE_NAMES)}. Retrain or restore the correct file."
        )
        st.stop()
    if not hasattr(model, "predict"):
        st.error("Loaded object is not a predictor (missing `.predict`).")
        st.stop()
    return model


def model_info(model) -> dict:
    """Return only values measured from the live estimator."""
    import sklearn

    try:
        coef = np.asarray(model.coef_[0], dtype=float)
        intercept = float(np.asarray(model.intercept_).ravel()[0])
        has_coef = True
    except Exception:
        coef, intercept, has_coef = None, None, False
    return {
        "algorithm": type(model).__name__,
        "n_features": int(getattr(model, "n_features_in_", len(FEATURE_NAMES))),
        "classes": list(getattr(model, "classes_", [])),
        "coef": coef,
        "intercept": intercept,
        "has_coef": has_coef,
        "has_proba": hasattr(model, "predict_proba"),
        "trained_with": TRAINED_SKLEARN_VERSION,
        "runtime_sklearn": sklearn.__version__,
        "sha256": file_sha256(MODEL_PATH)[:16],
    }


def predict(model, values: list[float]) -> dict:
    """Run one prediction. Raises RuntimeError with user-safe message on failure."""
    frame = pd.DataFrame([values], columns=FEATURE_NAMES)
    try:
        pred = int(model.predict(frame)[0])
    except Exception as e:
        raise RuntimeError(f"Prediction failed: {e}") from e

    proba: np.ndarray | None = None
    if hasattr(model, "predict_proba"):
        try:
            proba = np.asarray(model.predict_proba(frame)[0], dtype=float)
        except Exception:
            proba = None

    if proba is not None and len(proba) == 2:
        risk = float(np.clip(proba[1], 0.0, 1.0)) * 100.0
        confidence = float(np.clip(proba[pred], 0.0, 1.0)) * 100.0
    else:
        # Estimator without probability output: fall back to class only.
        risk = 100.0 if pred == 1 else 0.0
        confidence = float("nan")

    return {
        "prediction": pred,
        "risk_pct": risk,
        "confidence_pct": confidence,
        "has_proba": proba is not None,
    }


def risk_band(risk_pct: float) -> tuple[str, str]:
    """Screening band for display. Not a diagnosis."""
    if risk_pct < 20:
        return ("Low", "green")
    if risk_pct < 50:
        return ("Moderate", "orange")
    if risk_pct < 80:
        return ("High", "red")
    return ("Very high", "red")


def log_odds_contributions(model, values: list[float]) -> pd.DataFrame | None:
    """Per-feature coef*x contributions (log-odds units) for transparency."""
    try:
        coef = np.asarray(model.coef_[0], dtype=float)
    except Exception:
        return None
    rows = []
    for name, c, v in zip(FEATURE_NAMES, coef, values):
        contrib = float(c * v)
        rows.append(
            {
                "Feature": name,
                "Value": round(float(v), 3),
                "Coef": round(float(c), 4),
                "Contribution": round(contrib, 2),
                "Impact": "Increases score" if contrib > 0 else "Decreases score",
            }
        )
    df = pd.DataFrame(rows).sort_values(
        "Contribution", key=lambda s: s.abs(), ascending=False
    )
    return df.reset_index(drop=True)
