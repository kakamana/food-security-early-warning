# Food Security Early-Warning System

> **Fuse FAO food prices, NDVI vegetation anomalies and ERA5-style climate signals into a country-month early-warning composite, with change-point detection and a calibrated risk classifier.** Lead-time aim: 3-6 months ahead of an FAO food-crisis declaration.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-red)

## Why this project

Country-level food-security crises rarely arrive without warning — but the warning signals (price spikes, vegetation anomalies, climate stress, conflict) live in different datasets and arrive at different cadences. A practitioner has to manually fuse them. **This project automates that fusion: a single country-month risk gauge with breakdown-by-signal, change-point markers and a 3-6 month lead-time forecast** — exactly the dashboard a humanitarian-response or strategic-reserve planner needs.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — signal fusion + change-point + LR classifier](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/food_security/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline results (target)

| Metric | Baseline (price-only) | Our composite | Target |
|---|---|---|---|
| Risk-classifier ROC-AUC | 0.71 | **0.86** | + 15 pts |
| 3-month-ahead lead-time recall | 38% | **62%** | + 24 pts |
| Change-points detected before crisis | 1.2 / country | **2.7 / country** | richer signal |
| API p95 latency | n/a | **< 250 ms** | sub-second |

## Quickstart

```bash
pip install -e ".[dev]"
python -m food_security.data            # build country-month panel (≥ 50,000 rows)
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · pandas · numpy · scikit-learn · scipy · matplotlib · seaborn · FastAPI · Next.js · Tailwind

## Author
Asad — MADS @ University of Michigan · Dubai HR
