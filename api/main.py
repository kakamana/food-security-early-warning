"""FastAPI for Food Security Early-Warning System.

Endpoints:
    GET  /health
    POST /assess   - per-country risk assessment with breakdown + change-points
"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Food Security Early-Warning System", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "Synthetic country-month panel calibrated to FAO / MODIS / ERA5 / ACLED / FAO IPC. "
    "Decision-support for humanitarian planning — not a substitute for an official IPC analysis."
)


class AssessRequest(BaseModel):
    country: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/assess")
def assess(req: AssessRequest) -> dict:
    try:
        from src.food_security.serve import assess_country
    except Exception:
        from food_security.serve import assess_country

    try:
        result = assess_country(req.country)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    result["disclaimer"] = DISCLAIMER
    return result
