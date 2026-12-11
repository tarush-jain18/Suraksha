# Suraksha — Cyclone Impact & Infrastructure Vulnerability Forecaster for Odisha

Suraksha turns a cyclone's forecast track into a district-level picture of who and what is at risk in Odisha, and drafts the advisories that disaster authorities need to act on it.

**Live dashboard:** https://suraksha-azure.vercel.app

## What it does

- **Track-based hazard modelling** — reads a cyclone's track and forecast points and computes wind hazard by distance from the eye for each location.
- **Vulnerability scoring** — combines population, infrastructure, agriculture and healthcare exposure into a single vulnerability score per area.
- **Impact forecast** — projects impact at different lead times (e.g. +12 h, +24 h, +48 h) and classifies risk as LOW / MODERATE / HIGH / VERY HIGH / EXTREME.
- **Historical comparison** — compares the current storm with past Odisha cyclones (IBTrACS North Indian Ocean records).
- **Early-warning pipeline** — evaluates trigger conditions, prioritises the relevant authorities (district disaster management, municipal, block administration, emergency services), generates a Gemini-written advisory, and dispatches it (mock mode by default).
- **Dashboard** — Next.js app with live cyclone view, impact map (Leaflet), risk analysis, forecast timeline, alerts, Gemini advisory, data sources and documentation pages.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, FastAPI, Uvicorn, pandas, GeoPandas, Shapely, scikit-learn |
| Data | Google Earth Engine (population/exposure), Open-Meteo (weather), IBTrACS (historical tracks), Odisha GeoJSON |
| AI | Google Gemini (`google-genai`) for authority advisories |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Leaflet / react-leaflet, Recharts |
| Hosting | Vercel (frontend) |

## Repository structure

```
suraksha/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers: cyclones, current, risk, history, alerts
│   │   ├── services/     # hazard, vulnerability, impact, risk, early-warning, dispatch, Gemini
│   │   │   └── data_sources/   # Earth Engine, weather, IBTrACS, population, healthcare…
│   │   ├── models/ database/ utils/
│   │   └── main.py
│   ├── data/             # geospatial, historical and processed datasets
│   ├── scripts/generate_dashboard_json.py
│   └── requirements.txt
└── frontend/             # Next.js dashboard
    ├── app/              # pages: live-cyclones, impact-map, risk-analysis, alerts, …
    └── public/data/      # pre-generated dashboard JSON
```

## Getting started

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# optional
export GEMINI_API_KEY=your_key        # advisories
export DISPATCH_MODE=mock             # "live" to actually send advisories

uvicorn app.main:app --reload --port 8000
```

Earth Engine features need an authenticated Google Cloud project (`earthengine authenticate`). The project ID is set in `app/services/data_sources/earth_engine.py`.

API docs are then at http://localhost:8000/docs.

### Frontend

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

Open http://localhost:3000.

### Regenerating dashboard data

```bash
cd backend
python scripts/generate_dashboard_json.py
```

## Main API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/cyclones/` | List cyclones |
| GET | `/api/cyclones/current` | Currently active cyclone |
| GET | `/api/cyclones/current/odisha-impact` | Impact of the active storm on Odisha |
| GET | `/api/cyclones/{id}/track` | Observed track |
| GET | `/api/cyclones/{id}/forecast` | Forecast points |
| GET | `/api/cyclones/{id}/impact/{hours}` | Impact at a lead time |
| GET | `/api/cyclones/{id}/infrastructure` | Infrastructure exposure |
| GET | `/api/cyclones/{id}/map` | Map-ready output |
| GET | `/api/cyclones/{id}/warning` | Early-warning trigger status |
| GET | `/api/cyclones/{id}/advisory/{hours}` | Gemini advisory |
| POST | `/api/cyclones/{id}/dispatch` | Dispatch advisories to authorities |
| GET | `/api/risk/{region}` | Regional risk |
| GET | `/api/history/{region}/compare/{id}` | Compare with past cyclones |
| GET | `/api/alerts/` | Recent alerts |

## Authors

- [Tarush Jain](https://github.com/tarush-jain18)
- [Tanishka Singh](https://github.com/Tanscode24)

## License

[MIT](LICENSE)
