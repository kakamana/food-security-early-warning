"""Synthetic country-month food-security panel.

40 countries × 144 months × ~9 sub-region draws ≈ 51,840 rows.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
RAW = DATA_DIR / "raw"
PROCESSED = DATA_DIR / "processed"

COUNTRIES = [
    "Yemen", "Somalia", "South Sudan", "Sudan", "Ethiopia", "Kenya", "Uganda",
    "Tanzania", "Mozambique", "Madagascar", "Malawi", "Zambia", "Zimbabwe",
    "Niger", "Nigeria", "Mali", "Burkina Faso", "Chad", "DRC", "CAR",
    "Afghanistan", "Pakistan", "Bangladesh", "Myanmar", "Sri Lanka",
    "Yemen-North", "Yemen-South",
    "Haiti", "Venezuela", "Colombia", "Honduras", "Guatemala", "El Salvador",
    "Egypt", "Lebanon", "Syria", "Iraq", "Jordan",
    "Mauritania", "Senegal",
]
COUNTRIES = COUNTRIES[:40]

# Per-country baselines: (price_base, ndvi_base, ndvi_seasonality_amp, climate_volatility, conflict_lambda, base_crisis_rate)
COUNTRY_PROFILES = {}
np_rng_init = np.random.default_rng(7)
for c in COUNTRIES:
    COUNTRY_PROFILES[c] = (
        float(np_rng_init.uniform(95, 130)),       # price index baseline
        float(np_rng_init.uniform(0.20, 0.55)),    # NDVI mean baseline
        float(np_rng_init.uniform(0.05, 0.20)),    # NDVI seasonality amp
        float(np_rng_init.uniform(0.5, 2.5)),      # climate volatility
        float(np_rng_init.uniform(0.3, 12.0)),     # conflict events rate
        float(np_rng_init.uniform(0.03, 0.18)),    # crisis base rate
    )

START_MONTH = "2013-01-01"
N_MONTHS = 144
SUB_REGION_DRAWS = 9


def _global_price_shock(t_idx: int) -> float:
    """Approximate the FAO Food Price Index global wave: 2008, 2011, 2022 spikes."""
    yr = 2013 + t_idx // 12
    base = 0.0
    if yr in (2014, 2015):
        base += 4.0
    if yr in (2017, 2018):
        base -= 3.0
    if yr in (2022, 2023):
        base += 12.0  # Russia-Ukraine spike
    if yr == 2024:
        base += 5.0
    return float(base)


def make_panel(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    months = pd.date_range(start=START_MONTH, periods=N_MONTHS, freq="MS")

    rows = []
    for c in COUNTRIES:
        price_base, ndvi_base, ndvi_amp, climvol, conflict_lambda, crisis_base = COUNTRY_PROFILES[c]
        for sub in range(SUB_REGION_DRAWS):
            sub_label = f"{c}-S{sub+1}"
            sub_drift = rng.normal(0, 0.5)
            for t_idx, m in enumerate(months):
                seas = np.sin(2 * np.pi * m.month / 12)
                price = price_base + _global_price_shock(t_idx) + sub_drift + rng.normal(0, 4)
                ndvi = ndvi_base + ndvi_amp * seas + rng.normal(0, 0.04)
                ndvi = float(np.clip(ndvi, 0.05, 0.85))
                ndvi_anom = ndvi - (ndvi_base + ndvi_amp * seas)
                rainfall = float(max(rng.normal(70 + 60 * seas, 25 * climvol), 0))
                temp_anom = float(rng.normal(0, 1.0 * climvol))
                conflict = int(rng.poisson(conflict_lambda))

                # Generate label as a probabilistic function of the signals
                stress_score = (
                    0.020 * (price - price_base)
                    - 4.0 * ndvi_anom
                    - 0.005 * (rainfall - 70)
                    + 0.20 * temp_anom
                    + 0.05 * conflict
                )
                p_crisis = crisis_base + 0.04 * stress_score
                p_crisis = float(np.clip(p_crisis, 0.0, 0.85))
                label = int(rng.random() < p_crisis)

                rows.append({
                    "country": c,
                    "sub_region": sub_label,
                    "month": m,
                    "food_price_index": float(price),
                    "ndvi_mean": ndvi,
                    "ndvi_anomaly": float(ndvi_anom),
                    "rainfall_mm": rainfall,
                    "temp_anomaly": temp_anom,
                    "conflict_events": conflict,
                    "food_security_label": label,
                })
    return pd.DataFrame(rows)


def write_processed() -> pd.DataFrame:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    panel = make_panel()
    panel.to_parquet(PROCESSED / "country_month_panel.parquet", index=False)
    return panel


if __name__ == "__main__":
    panel = write_processed()
    print(f"wrote {len(panel):,} rows -> data/processed/country_month_panel.parquet")
    print(f"countries: {panel['country'].nunique()}  months: {panel['month'].nunique()}")
    print(f"crisis rate: {panel['food_security_label'].mean():.3f}")
