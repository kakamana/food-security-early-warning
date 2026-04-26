# Business Requirements — Food Security Early-Warning (#125)

## 1. Problem Statement
Food-security crises rarely arrive without warning, but the warning signals (food prices, vegetation health, climate stress, conflict) live in different datasets at different cadences. Humanitarian-response and strategic-reserve planners want a **single country-month risk gauge** that fuses these signals, flags the change-points, and gives a 3-6 month lead-time forecast — so they can preposition aid and lock in supply contracts before prices spike.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| WFP / FAO analyst | Earlier warning of crisis | 3-mo-ahead recall ≥ 60% |
| Strategic-reserve planner | Inventory lead-time | Risk gauge per country, monthly |
| Donor / ministry | Decide where to allocate budget | Risk-ranked country list with breakdown |
| Researcher | Methodology audit | Open spec, reproducible synthetic substrate |

## 3. Business Objectives
1. Country-month composite risk index combining ≥ 4 signal layers.
2. Calibrated risk classifier with ROC-AUC ≥ 0.85 and 3-mo-ahead recall ≥ 60%.
3. Per-country change-point detection with ≥ 2 change-points before any IPC-classified crisis.
4. API: `/assess` returns risk level + signal breakdown + change-points + lead-time months.

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| ROC-AUC | Holdout discrimination | ≥ 0.86 | 0.71 |
| 3-mo-ahead recall | Fraction of crises flagged 3 months before | ≥ 0.60 | 0.38 |
| Change-points detected pre-crisis | Mean / country | ≥ 2.5 | 1.2 |
| API p95 latency | Per-country assessment | < 250 ms | – |

## 5. Scope
**In scope:** synthetic country-month panel (≥ 30 countries × ≥ 120 months); composite index; CUSUM change-point; LR classifier; API + UI.
**Out of scope:** sub-national mapping; per-commodity price modelling; trade-flow simulation.

## 6. Constraints & Assumptions
- **Data**: synthetic, calibrated to FAO / MODIS / ERA5 / ACLED aggregate distributions.
- **Compute**: CPU-only.
- **Latency**: API < 250 ms.

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| False positives in low-risk countries | Medium | High | Per-country baselines + min-event threshold |
| Synthetic crisis labelling not aligned with FAO IPC | High | Medium | Explicit caveat; calibration anchor in data card |
| Composite weights contested | Medium | Medium | Expose weights in API; sensitivity sweep |
| Lead-time over-promised | Medium | High | Report calibration curve + per-country lead-time distribution |

## 8. Timeline
- **Week 1** — Data generator + EDA
- **Week 2** — Composite index + change-point
- **Week 3** — LR classifier + lead-time analysis
- **Week 4** — API + UI + model card
- **Week 5** — Content + ship
