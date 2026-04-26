"""Inference helpers for the food-security API."""
from __future__ import annotations

import datetime as dt
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from . import data as data_mod
from . import features as feat_mod
from . import models as models_mod

PROCESSED = Path(__file__).resolve().parents[2] / "data" / "processed"


def _level_from_proba(p: float) -> str:
    if p < 0.20:
        return "low"
    if p < 0.40:
        return "moderate"
    if p < 0.65:
        return "elevated"
    return "high"


@lru_cache(maxsize=1)
def _artifacts() -> dict:
    panel_path = PROCESSED / "country_month_panel.parquet"
    if panel_path.exists():
        panel = pd.read_parquet(panel_path)
    else:
        panel = data_mod.write_processed()
    feats = feat_mod.build_feature_frame(panel).dropna(subset=feat_mod.CLASSIFIER_FEATURES)
    try:
        clf = models_mod.load("risk_lr.pkl")
    except FileNotFoundError:
        clf = models_mod.train_risk_classifier(feats)
        models_mod.save(clf, "risk_lr.pkl")
    feats = feats.assign(risk_proba=clf.predict_proba(feats)[:, 1])
    return {"panel": panel, "features": feats, "classifier": clf}


def assess_country(country: str) -> dict:
    art = _artifacts()
    feats = art["features"]
    sub = feats[feats["country"] == country]
    if sub.empty:
        return {"error": f"unknown country '{country}'"}

    latest = sub.sort_values("month").groupby("sub_region").tail(1)
    risk_p = float(latest["risk_proba"].mean())

    # Signal breakdown — average of the four z-scored signals at the latest month
    breakdown = {
        "price_z": float(latest["price_z"].mean()),
        "ndvi_z": float(latest["ndvi_z"].mean()),
        "climate_z": float(latest["climate_z"].mean()),
        "conflict_z": float(latest["conflict_z"].mean()),
        "composite": float(latest["composite"].mean()),
    }

    # Change-points (per-country, on aggregated composite)
    cps = models_mod.cusum_change_points(sub.groupby("month")["composite"].mean())
    cp_months = (
        sub.groupby("month")["composite"].mean().reset_index().iloc[cps]["month"].tolist()
    )
    cp_months = [str(pd.Timestamp(m).date()) for m in cp_months]

    # Lead-time on this country's history
    lt = models_mod.lead_time_per_country(sub, sub["risk_proba"].to_numpy())
    lead_months_med = int(lt["lead_months"].median()) if len(lt) else 0

    timeline = sub.groupby("month").agg(
        risk_proba=("risk_proba", "mean"),
        composite=("composite", "mean"),
        food_security_label=("food_security_label", "max"),
    ).reset_index()
    timeline["month"] = timeline["month"].astype(str)

    return {
        "country": country,
        "risk_level": _level_from_proba(risk_p),
        "risk_probability": risk_p,
        "signal_breakdown": breakdown,
        "change_points": cp_months,
        "lead_time_months": lead_months_med,
        "timeline": timeline.to_dict(orient="records"),
        "as_of": dt.date.today().isoformat(),
    }
