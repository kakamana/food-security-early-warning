"""Feature engineering: signal z-scoring, composite index, lags."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DEFAULT_WEIGHTS = {
    "price": 0.30,
    "ndvi": 0.30,
    "climate": 0.20,
    "conflict": 0.20,
}


def _z_within(group: pd.Series) -> pd.Series:
    mu = group.mean()
    sd = group.std() or 1.0
    return (group - mu) / sd


def add_zscored_signals(panel: pd.DataFrame) -> pd.DataFrame:
    """Within-country z-scores for the four signal columns."""
    out = panel.sort_values(["country", "month"]).copy()
    out["price_z"] = out.groupby("country")["food_price_index"].transform(_z_within)
    out["ndvi_z"] = out.groupby("country")["ndvi_anomaly"].transform(_z_within)
    out["climate_z"] = out.groupby("country").apply(
        lambda g: _z_within(0.5 * (-g["rainfall_mm"]) + 0.5 * g["temp_anomaly"])
    ).reset_index(level=0, drop=True)
    out["conflict_z"] = out.groupby("country")["conflict_events"].transform(_z_within)
    return out


def add_composite(
    panel: pd.DataFrame,
    weights: dict[str, float] | None = None,
) -> pd.DataFrame:
    weights = weights or DEFAULT_WEIGHTS
    out = panel.copy()
    out["composite"] = (
        weights["price"] * out["price_z"]
        - weights["ndvi"] * out["ndvi_z"]   # higher NDVI = lower risk
        + weights["climate"] * out["climate_z"]
        + weights["conflict"] * out["conflict_z"]
    )
    return out


def add_lags(
    panel: pd.DataFrame,
    cols: tuple[str, ...] = ("price_z", "ndvi_z", "climate_z", "conflict_z", "composite"),
    lags: tuple[int, ...] = (1, 3, 6),
) -> pd.DataFrame:
    out = panel.sort_values(["country", "sub_region", "month"]).copy()
    for col in cols:
        for lag in lags:
            out[f"{col}_lag{lag}"] = out.groupby(["country", "sub_region"])[col].shift(lag)
    return out


def add_rolling(
    panel: pd.DataFrame,
    cols: tuple[str, ...] = ("price_z", "ndvi_z", "climate_z", "conflict_z"),
    windows: tuple[int, ...] = (3, 12),
) -> pd.DataFrame:
    out = panel.sort_values(["country", "sub_region", "month"]).copy()
    for col in cols:
        for w in windows:
            out[f"{col}_roll{w}"] = (
                out.groupby(["country", "sub_region"])[col]
                .transform(lambda s: s.rolling(window=w, min_periods=1).mean())
            )
    return out


CLASSIFIER_FEATURES = [
    "price_z", "ndvi_z", "climate_z", "conflict_z", "composite",
    "price_z_lag1", "ndvi_z_lag1", "climate_z_lag1", "conflict_z_lag1", "composite_lag1",
    "price_z_lag3", "ndvi_z_lag3", "climate_z_lag3", "conflict_z_lag3", "composite_lag3",
    "price_z_roll3", "ndvi_z_roll3", "climate_z_roll3", "conflict_z_roll3",
    "price_z_roll12", "ndvi_z_roll12", "climate_z_roll12", "conflict_z_roll12",
]


def build_feature_pipeline() -> Pipeline:
    pre = ColumnTransformer(
        transformers=[("num", Pipeline([("scaler", StandardScaler())]), CLASSIFIER_FEATURES)]
    )
    return Pipeline(steps=[("pre", pre)])


def build_feature_frame(panel: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.DataFrame:
    out = add_zscored_signals(panel)
    out = add_composite(out, weights=weights)
    out = add_lags(out)
    out = add_rolling(out)
    return out
