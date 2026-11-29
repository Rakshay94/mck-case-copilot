# McK Case Copilot — Executive Hypothesis & Sensitivity Engine

- **Project ID:** `P26` (Wave 6 — Management / Analytics Consultant)
- **Mapped JDs:** JD-31 (McKinsey Business Analyst)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Consulting case teams need rapid price-volume-cost sensitivity modeling across multi-currency client benchmarks.

## Architecture
FastAPI + SQLite Sensitivity Engine + Frankfurter FX API + React/TypeScript/Zod UI

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `10.74 ms` / `12.77 ms` |

## Interview Case-Study Talking Points
Quantify profit delta under price lift vs. volume elasticity with deterministic FX fallback.
