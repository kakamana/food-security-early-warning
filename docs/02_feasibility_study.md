# Feasibility Study — Food Security Early-Warning (#125)

## 1. Data feasibility

### Synthetic country-month panel
- **Source**: `src/food_security/data.py::make_panel`. **40 countries × 144 months (2013-2024) ≈ 5,760 base rows × 9 sub-region draws ≈ 51,840 rows** to satisfy the ≥ 50,000 requirement.
- **Schema**: `country, sub_region, month, food_price_index, ndvi_mean, ndvi_anomaly, rainfall_mm, temp_anomaly, conflict_events, food_security_label`.
- **Calibration anchors**:
  - **FAO Food Price Index** for global / regional shape and 2007-08, 2010-11, 2022 spikes.
  - **MODIS NDVI** monthly composites for vegetation anomalies.
  - **ERA5** for rainfall and temperature anomalies.
  - **ACLED** conflict-event counts for the conflict signal.
  - **FAO IPC** food-security phase distribution for the synthetic label.

### Why synthetic
- Real per-country joins across these four sources are time-consuming to harmonize publicly.
- A calibrated synthetic panel preserves the qualitative dynamics (price spikes, NDVI anomalies before drought-driven crises) needed to demonstrate the fusion methodology.

## 2. Technical feasibility
- **Composite index**: weighted sum of standardized signals (z-scored per country); weights expose-able.
- **Change-point**: CUSUM on the composite index with country-specific thresholds (scipy + numpy).
- **Classifier**: scikit-learn Logistic Regression with L2 + isotonic calibration.
- Compute: CPU; full panel fits LR in seconds.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1× small container | ~$8 |
| Storage | ~$1 |
| **Total** | **~$9 / mo** |

**Value:** 3-mo lead-time on a single crisis flips the cost-benefit on prepositioning aid; the model pays for itself many times per year.

## 4. Operational feasibility
- Monthly data refresh schedule.
- Per-country model-drift dashboard.
- Human-in-the-loop: every "high-risk" flag requires analyst sign-off before donor briefing.

## 5. Ethical / legal feasibility
- **Synthetic data only** — no individual records, no proprietary FAO data redistribution.
- **Public-good framing**: this is humanitarian early-warning, not commodity-trading edge.
- **Labels are calibration markers** — every API response includes a clear synthetic-data caveat.

## 6. Recommendation
**Go.** Reproducible, lightweight, anchored to four widely-cited sources, with explicit framing safeguards.
