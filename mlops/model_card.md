# Model Card — Food Security Early-Warning Bundle (#125)

## Intended use
Per-country month-level food-security risk assessment combining FAO-style price, MODIS-style NDVI anomaly, ERA5-style climate stress, and ACLED-style conflict signals. Decision-support for humanitarian planning, not a substitute for FAO IPC analysis.

## Training data
Synthetic country-month panel (≥ 50,000 rows) calibrated to FAO/MODIS/ERA5/ACLED/FAO IPC distributions. See `data/data_card.md`.

## Model family
- Within-country z-scored signal layers
- Linear weighted composite index
- Page (1954) CUSUM change-point on the composite
- LogisticRegression (L2 + isotonic-calibrated) classifier

## Metrics (held-out, to be filled)
| Metric | Target |
|--------|--------|
| ROC-AUC | ≥ 0.86 |
| 3-mo-ahead recall | ≥ 0.60 |
| Mean change-points / country before crisis | ≥ 2.5 |
| API p95 latency | < 250 ms |

## Limitations
- Synthetic data; labels are illustrative, not real IPC determinations.
- Conflict signal is summary count only.
- Composite-weights are defaults; user-adjustable in the API.

## Ethical considerations
- Public-good framing — humanitarian early-warning, not commodity-trading edge.
- Disclaimer in every API response.
- Human-in-the-loop required before donor briefings.

## Retraining
Monthly refresh on the rolling panel; retrain trigger on > 5pt ROC-AUC drop.

## Ownership
- On-call DS: Asad
- Runbook: `mlops/runbook.md`
