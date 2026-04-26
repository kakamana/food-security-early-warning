# Data Card — Food Security Panel (#125)

## Composition

| Layer | Built by | Rows × cols | Purpose |
|-------|----------|-------------|---------|
| Country-month panel | `src/food_security/data.py::make_panel` | **≥ 50,000 × 10** | Risk-fusion substrate |

## Schema

| Column | Type | Description |
|--------|------|-------------|
| `country` | str | One of 40 countries |
| `sub_region` | str | One of ~9 sub-region draws per country (gives row volume) |
| `month` | datetime | Month-start date |
| `food_price_index` | float | FAO-style index (national, base 2014-16=100) |
| `ndvi_mean` | float ∈ [0, 1] | MODIS-style monthly NDVI mean |
| `ndvi_anomaly` | float | Deviation from country-month climatology |
| `rainfall_mm` | float | Monthly total |
| `temp_anomaly` | float | Deviation from 30-yr climatology (°C) |
| `conflict_events` | int | ACLED-style monthly count |
| `food_security_label` | int | 1 if IPC phase ≥ 3 (Crisis) |

## Calibration anchors
- **FAO Food Price Index** monthly: shape + 2007-08 / 2010-11 / 2022 spikes.
- **MODIS NDVI** typical [0.1, 0.7] tropical / sub-tropical range.
- **ERA5** monthly anomalies typical ±2 σ.
- **ACLED** event counts: heavy-tail per country.
- **FAO IPC** crisis-month base rate ~ 8% across the chosen countries.

## Limitations
- Synthetic; labels are illustrative, not IPC-determined.
- Sub-region is a synthetic draw to bring row count above 50k; not a real admin unit.

## PII
None.

## Reproducing
```bash
python -m food_security.data
```
Deterministic with `seed=42`.

## Licensing
- Synthetic data — MIT (this repo).
- Methodology cites FAO / MODIS / ERA5 / ACLED / FAO IPC.
