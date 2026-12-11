# Audit Report — Suraksha

Audit date: 2026-12-11 · Commit audited: `7d8cdaf`

**Verified** = confirmed by reading the code. **Potential** = depends on deployment configuration or data that wasn't tested.

## 1. Project overview

Suraksha estimates cyclone *impact risk* for Odisha. It combines a cyclone's track and forecast points with location context (population, infrastructure, healthcare, elevation, distance to the coast, rainfall) into hazard, exposure, vulnerability and risk scores. It generates Gemini advisories for authorities and can dispatch them (mock by default; live email/SMS/webhook when configured). The frontend is a Next.js dashboard served from pre-generated JSON.

**Important framing:** this is a heuristic impact-risk model built on top of track data. It is **not** a weather forecast, and it does not replace IMD or OSDMA warnings.

## 2. Existing architecture

- `backend/app/api/` holds five routers (cyclones, current, risk, history, alerts). `cyclone.py` alone is about 2,300 lines.
- `backend/app/services/` holds the core models: `hazard.py` (haversine distance, wind decay, rainfall and surge hazard), `vulnerability.py`, `risk_engine.py` (exposure, vulnerability and risk with modifiers), `impact_engine.py`, `track_forecast.py`, plus the early-warning trigger, monitor, pipeline and dispatch modules.
- `backend/app/services/data_sources/` covers Earth Engine, Open-Meteo, IBTrACS, healthcare and infrastructure.
- `backend/scripts/generate_dashboard_json.py` writes the frontend's 22 MB `dashboard.json`.

That's about 19,000 lines of Python.

## 3. Current strengths

- The core scoring functions (`hazard`, `vulnerability`, `risk_engine`) are small, pure and deterministic, which makes them easy to test.
- Scores are clamped to [0, 1], and the risk score uses modifiers so exposure can't zero out hazard.
- The `/impact/{hours}` endpoint validates forecast hours and returns proper 400/404 errors.
- Dispatch defaults to `mock` mode.

## 4. Critical bugs

| ID | Priority | Status | Finding |
|---|---|---|---|
| SU-0 | **P0** | Verified (found during fixing) | **The dashboard dispatches on every page load.** `frontend/app/page.tsx` sends `POST /api/cyclones/CY001/dispatch?hours=36` in a `useEffect` when the page opens, and then tells the visitor that "mail and SMS notifications have been sent". Combined with SU-1, every public visitor would trigger a dispatch, and in live mode a real email to authorities. |
| SU-1 | **P0** | Verified / Potential impact | **The dispatch endpoint has no authentication.** `POST /api/cyclones/{id}/dispatch` (default `force=true`) sends authority advisories. With `DISPATCH_MODE=live` and `EMAIL_ENABLED`, anyone who can reach the API can trigger real emails to disaster authorities. The default mock mode limits the impact, but the endpoint should never be public. |
| SU-2 | **P1** | Verified | **A GET request has side effects.** `GET /api/cyclones/{id}/monitor?action=start|stop` starts and stops the background early-warning monitor. GET must be safe: link prefetchers, crawlers or a cross-site `<img>` can toggle it. It is also unauthenticated. |
| SU-3 | **P1** | Verified | **Coordinates are not validated.** `latitude` and `longitude` query parameters accept any float (e.g. `latitude=500`). `calculate_distance` doesn't check ranges, so invalid input produces nonsense distances instead of a 422. |
| SU-4 | P1 | Verified | **Negative inputs produce negative vulnerability.** The `calculate_*_vulnerability` functions cap at 1.0 but have no lower bound, so negative density or percentage gives negative scores. |
| SU-5 | P1 | Verified | **Surge hazard is non-zero far inland.** `calculate_surge_hazard` gives 50% weight to wind alone, so a site 500 km from the coast still receives surge hazard up to 0.5 (plus 0.2 at sea-level elevation). Storm surge is a coastal phenomenon; the coast factor should gate the result, not add to it. |
| SU-6 | P1 | Verified | **The Google Cloud project is hard-coded.** `PROJECT_ID = "krishi-kalyan-cb17c"` appears in three Earth Engine modules (and belongs to another project). It should come from an environment variable. |

## 5. Code quality issues

- `api/cyclone.py` is about 2,300 lines and `data_sources/current_cyclone.py` about 2,500. Route handlers contain business logic.
- `ruff` reports 10 unused imports and 4 unused variables. There are 18 broad `except Exception` blocks.
- Units are implicit: `cyclone_wind / 200` doesn't say whether wind is in knots or km/h.
- The frontend README was create-next-app boilerplate (since replaced).

## 6. Testing gaps

There are no tests. The pure scoring functions and API validation are untested.

## 7. Security concerns

SU-1 and SU-2 above, plus:
- CORS allows credentials from three origins (acceptable). There is no rate limiting.
- *Potential:* `DISPATCH_MODE`, `EMAIL_ENABLED` and Gmail credentials are read from the environment (good), but there is no `.env.example`.

## 8. Performance and scalability

- The frontend loads a 22 MB `dashboard.json` and an identical 22 MB `dashboard-ui.json`. Both are committed, so the repo carries 44 MB of generated data.
- *Potential:* heavy imports such as `geopandas` and Earth Engine are pulled in on routes that don't need them.

## 9. Reproducibility problems

- `backend/data/historical/raw/ibtracs.NI.list.v04r01.csv` is referenced but not committed, and there are no download instructions.
- Earth Engine requires the hard-coded project (SU-6).
- There is no `.env.example` and no documented Python version.
- The model constants (decay length 150 km, wind/200, thresholds) aren't documented or justified with sources.

## 10. Prioritized improvement plan

| Priority | Item |
|---|---|
| P0 | Protect dispatch with an admin API key (`X-Admin-Key`); refuse live dispatch when no key is configured (SU-1) |
| P1 | Move monitor control to `POST` and protect it (SU-2); validate coordinates and Odisha bounds with FastAPI `Query` constraints (SU-3); bound the vulnerability inputs (SU-4); gate surge hazard by distance to the coast (SU-5); make the Earth Engine project configurable (SU-6) |
| P1 | Add a pytest suite: haversine against known city pairs, hazard decay and monotonicity, risk thresholds, API validation (422/400/404) with data sources mocked |
| P2 | Add `.env.example` and CI; document units and model assumptions in `docs/MODEL.md`; add a clear "not an official forecast" disclaimer; stop committing the duplicate 22 MB JSON |
| P3 | Split `cyclone.py` into service functions |

## Status after fixes (local commit `fix: stop automatic dispatch …`)

SU-0, SU-1, SU-2, SU-3, SU-4, SU-5 and SU-6 are fixed, each with a regression test. The test suite went from 0 to 56 tests, and lint plus CI are in place. Splitting the large route modules (P3) is still open.
