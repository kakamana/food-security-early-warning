"""Risk classifier (sklearn LR) + CUSUM change-point + lead-time analysis."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from .features import CLASSIFIER_FEATURES, build_feature_pipeline

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def train_risk_classifier(features: pd.DataFrame) -> Pipeline:
    y = features["food_security_label"].astype(int)
    base = LogisticRegression(
        penalty="l2", C=1.0, class_weight="balanced",
        max_iter=2000, solver="lbfgs",
    )
    pipe = Pipeline(
        steps=[
            ("preproc", build_feature_pipeline()),
            ("clf", CalibratedClassifierCV(estimator=base, method="isotonic", cv=5)),
        ]
    )
    pipe.fit(features, y)
    return pipe


def cusum_change_points(
    series: pd.Series,
    k_factor: float = 0.5,
    h_factor: float = 4.0,
) -> list[int]:
    """Page (1954) CUSUM positive-only. Returns list of integer indices where a change is declared."""
    s = series.fillna(0.0).to_numpy()
    if len(s) < 5:
        return []
    mu = float(np.nanmean(s))
    sigma = float(np.nanstd(s)) or 1.0
    k = k_factor * sigma
    h = h_factor * sigma
    c_pos = 0.0
    out: list[int] = []
    for i, v in enumerate(s):
        c_pos = max(0.0, c_pos + (v - mu) - k)
        if c_pos > h:
            out.append(i)
            c_pos = 0.0
    return out


def country_change_points(features: pd.DataFrame) -> dict[str, list[int]]:
    """Per-country CUSUM change-points indexed by month-position."""
    out: dict[str, list[int]] = {}
    for country, g in features.groupby("country"):
        gg = g.sort_values("month")
        # Use a country-aggregated composite (mean across sub-regions) for clarity
        agg = gg.groupby("month")["composite"].mean().reset_index()
        out[country] = cusum_change_points(agg["composite"])
    return out


def lead_time_per_country(
    features: pd.DataFrame,
    risk_proba: np.ndarray,
    threshold: float = 0.4,
    max_lookback: int = 6,
) -> pd.DataFrame:
    """For each crisis month, find the earliest month within [t-max_lookback, t-1] where prob > threshold."""
    fdf = features.copy()
    fdf["risk_proba"] = risk_proba
    rows = []
    for (country, sub), g in fdf.groupby(["country", "sub_region"]):
        gg = g.sort_values("month").reset_index(drop=True)
        crisis_idx = gg.index[gg["food_security_label"] == 1].tolist()
        for ci in crisis_idx:
            lo = max(0, ci - max_lookback)
            window = gg.iloc[lo:ci]
            above = window.index[window["risk_proba"] >= threshold].tolist()
            if above:
                lead = ci - above[0]
            else:
                lead = 0
            rows.append({"country": country, "sub_region": sub, "crisis_idx": ci, "lead_months": int(lead)})
    return pd.DataFrame(rows)


def save(obj, name: str) -> Path:
    path = MODEL_DIR / name
    joblib.dump(obj, path)
    return path


def load(name: str):
    return joblib.load(MODEL_DIR / name)
