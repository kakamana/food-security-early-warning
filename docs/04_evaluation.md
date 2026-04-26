# Evaluation Plan — Food Security Early-Warning (#125)

## 1. Held-out test
- **Temporal**: train 2013-2020, test 2021-2024.
- **Country hold-out**: leave-5-countries-out for the transferability check.

## 2. Primary scorecard
| Metric | Target |
|--------|--------|
| ROC-AUC (test) | ≥ 0.86 |
| PR-AUC (test) | ≥ 0.55 |
| 3-mo-ahead recall | ≥ 0.60 |
| Brier (test) | ≤ 0.10 |
| Mean change-points / country before crisis | ≥ 2.5 |

## 3. Calibration
Reliability diagram for the calibrated LR.

## 4. Lead-time distribution
Histogram of lead-time months across all true crisis events; median + 25th-percentile.

## 5. Subgroup analysis
- Per region (Africa, Middle East, South Asia, Latin America)
- Per signal-driver (price-led vs NDVI-led vs conflict-led crises)

## 6. Sensitivity
- Sweep composite weights:
  - $(0.40, 0.20, 0.20, 0.20)$ price-heavy
  - $(0.20, 0.40, 0.20, 0.20)$ NDVI-heavy
  - $(0.25, 0.25, 0.25, 0.25)$ uniform
- Report ROC-AUC delta per setting.

## 7. Robustness
- Inject 10% noise on each input signal — recall drop < 5 pts.
- Drop the conflict signal — quantify the conflict-attributable lift.

## 8. Deployment readiness
- [ ] ROC-AUC ≥ 0.86
- [ ] 3-mo recall ≥ 0.60
- [ ] Change-point coverage ≥ 2.5 / country
- [ ] /assess returns full payload < 250 ms p95
- [ ] UI gauge + signal-contribution chart + change-point timeline
- [ ] Disclaimer in API + UI
