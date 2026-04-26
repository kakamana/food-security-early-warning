# Methodology — Food Security Early-Warning (#125)

## 1. Signals and notation

For country $c$ at month $t$, we observe four normalized signal components:

- $\tilde{p}_{c,t}$ — z-scored food-price index (within-country)
- $\tilde{n}_{c,t}$ — z-scored NDVI anomaly (negative = drought-stress)
- $\tilde{w}_{c,t}$ — z-scored rainfall + temperature stress (combined climate score)
- $\tilde{f}_{c,t}$ — z-scored ACLED-style conflict-event count

## 2. Composite early-warning index

$$
S_{c,t} = w_p \tilde{p}_{c,t} - w_n \tilde{n}_{c,t} + w_w \tilde{w}_{c,t} + w_f \tilde{f}_{c,t}
$$

Weights $(w_p, w_n, w_w, w_f) = (0.30, 0.30, 0.20, 0.20)$ by default — exposed in the API.
Negative sign on NDVI because higher NDVI = healthier vegetation = lower risk.

## 3. CUSUM change-point detection

We track the running standardized cumulative sum of $S_{c,t}$ within each country:

$$
C^+_{c,t} = \max\!\left(0, C^+_{c,t-1} + (S_{c,t} - \mu_c) - k\right)
$$

with reference value $k = 0.5 \sigma_c$ and decision threshold $h = 4 \sigma_c$. A change-point is declared when $C^+_{c,t} > h$; the CUSUM resets thereafter.

Reference: Page (1954), *Continuous Inspection Schemes*, **Biometrika** 41(1/2): 100-115.

## 4. Risk classifier

Binary target: `food_security_label = 1` if month is in IPC phase ≥ 3 (Crisis).

Features per (country, month):
- $\tilde{p}_{c,t}, \tilde{n}_{c,t}, \tilde{w}_{c,t}, \tilde{f}_{c,t}$
- Lagged versions at $t-1, t-3, t-6$
- Composite $S_{c,t}$
- Rolling 3-month and 12-month means of each signal
- Country fixed-effect (one-hot)

Model: **scikit-learn LogisticRegression** with `class_weight="balanced"`, L2 penalty, isotonic calibration via `CalibratedClassifierCV(cv=5)`. Why LR (not GBM): interpretability matters in humanitarian contexts where a coefficient table can be read by an analyst.

## 5. Lead-time analysis

For each true crisis month $t^*_c$ in country $c$:
- Look back 6 months and ask: was the predicted probability above the operating threshold at any point in $[t^* - 6, t^* - 1]$?
- The earliest month above threshold defines the **lead-time months**.
- Aggregate per-country: median lead-time, fraction of crises with ≥ 3-month lead.

## 6. Cross-validation
- **Temporal**: train on 2013-2020, test on 2021-2024.
- **Country hold-out**: leave-5-countries-out for transferability check.

## 7. Caveats
- Synthetic data — labels are calibration markers, not real IPC determinations.
- Conflict signal is summary-only (no event-type granularity).
- Compositional weights are defaults; sensitivity is non-trivial — see `docs/04_evaluation.md`.

## 8. References
- Page (1954), *Continuous Inspection Schemes*, Biometrika 41.
- FAO IPC (Integrated Food Security Phase Classification), https://www.ipcinfo.org/
- FAO Food Price Index, https://www.fao.org/worldfoodsituation/foodpricesindex/
- MODIS NDVI, https://modis.gsfc.nasa.gov/
- ERA5 reanalysis, https://www.ecmwf.int/en/forecasts/dataset/ecmwf-reanalysis-v5
- ACLED, https://acleddata.com/
- Backer & Billing (2021), *Validating famine early warning systems*, Food Policy 102.
