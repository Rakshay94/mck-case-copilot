from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="McK Case Copilot — Executive Hypothesis & Sensitivity Engine", version="0.1.0")


class CaseReq(BaseModel):
    case_id: str = Field(..., min_length=1, max_length=64)
    revenue_m: float = Field(..., gt=0)
    cost_m: float = Field(..., ge=0)
    price_lift_pct: float = Field(default=0.0)
    volume_drop_pct: float = Field(default=0.0)
    currency: str = Field(default="USD", min_length=3, max_length=3)


class CaseResp(BaseModel):
    case_id: str
    new_profit_m: float
    profit_delta_m: float
    fx_source: str
    recommendation: Literal["PURSUE_LEVER", "NEUTRAL", "REJECT_LEVER"]
    latency_ms: float


def fetch_fx(cur: str) -> str:
    if cur.upper() == "USD":
        return "native_usd"
    try:
        with httpx.Client(timeout=1.5) as c:
            r = c.get("https://api.frankfurter.app/latest", params={"from": "USD", "to": cur.upper()})
            r.raise_for_status()
            return "live_frankfurter_api"
    except Exception:
        return "circuit_breaker_fallback"


def run_case(req: CaseReq) -> CaseResp:
    t0 = time.perf_counter()
    fx_src = fetch_fx(req.currency)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cases (id TEXT, rev REAL, cost REAL)")
    conn.execute("INSERT INTO cases VALUES (?, ?, ?)", (req.case_id, req.revenue_m, req.cost_m))
    conn.close()
    base_profit = req.revenue_m - req.cost_m
    new_rev = req.revenue_m * (1.0 + req.price_lift_pct / 100.0) * (1.0 - req.volume_drop_pct / 100.0)
    new_cost = req.cost_m * (1.0 - req.volume_drop_pct / 100.0)
    new_profit = round(new_rev - new_cost, 3)
    delta = round(new_profit - base_profit, 3)
    rec: Literal["PURSUE_LEVER", "NEUTRAL", "REJECT_LEVER"] = "PURSUE_LEVER" if delta > 1.0 else ("REJECT_LEVER" if delta < -1.0 else "NEUTRAL")
    return CaseResp(
        case_id=req.case_id,
        new_profit_m=new_profit,
        profit_delta_m=delta,
        fx_source=fx_src,
        recommendation=rec,
        latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "mck-case-copilot"), "ts": datetime.now(UTC).isoformat()}


@app.post("/case-math", response_model=CaseResp)
def case_math(req: CaseReq, x_role: str = Header(default="ba_consultant")) -> CaseResp:
    if x_role not in {"ba_consultant", "em", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return run_case(req)


@app.get("/sample")
def sample() -> CaseResp:
    return run_case(CaseReq(case_id="CASE-PRICING-01", revenue_m=120.0, cost_m=80.0, price_lift_pct=8.0, volume_drop_pct=3.0))
