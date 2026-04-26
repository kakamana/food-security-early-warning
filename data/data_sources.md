# Data Sources — Food Security Early-Warning (#125)

## Primary

| # | Source | URL | Use | License |
|---|--------|-----|-----|---------|
| 1 | FAO Food Price Index | https://www.fao.org/worldfoodsituation/foodpricesindex/ | Price-shape calibration | FAO open data |
| 2 | MODIS NDVI | https://modis.gsfc.nasa.gov/ | Vegetation-anomaly calibration | NASA public |
| 3 | ERA5 reanalysis (climate) | https://www.ecmwf.int/en/forecasts/dataset/ecmwf-reanalysis-v5 | Climate calibration | Copernicus |
| 4 | ACLED | https://acleddata.com/ | Conflict-event calibration | ACLED terms |
| 5 | FAO IPC | https://www.ipcinfo.org/ | Crisis-label calibration | FAO open data |
| 6 | Synthetic country-month panel | `src/food_security/data.py` | Reproducible substrate | MIT |

## Secondary / reference

| Source | URL | Use |
|--------|-----|-----|
| FEWS NET | https://fews.net/ | Operational early-warning context |
| WFP HungerMap LIVE | https://hungermap.wfp.org/ | UI inspiration |
| Page (1954) CUSUM | https://www.jstor.org/stable/2333009 | Change-point method |

## Synthetic generator
`src/food_security/data.py::make_panel(seed=42)`. ≥ 50k rows; no download needed.

## Attribution
Cite FAO / MODIS / ERA5 / ACLED / FAO IPC if publishing derived results.
