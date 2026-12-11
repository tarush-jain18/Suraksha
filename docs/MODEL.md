# Impact-risk model

Suraksha ranks **relative cyclone impact risk** for locations in Odisha. It is a transparent, rule-based model built on a cyclone's track; it is **not a weather forecast** and does not replace warnings from IMD, OSDMA or other official agencies.

## Pipeline

```
hazard (0–1)  =  0.35·wind + 0.20·rainfall + 0.25·surge + 0.20·flood
exposure      =  0.45·population + 0.35·infrastructure + 0.20·agriculture
vulnerability =  weighted population, infrastructure, agriculture, healthcare (0–1)
risk          =  hazard × (0.6 + 0.4·exposure) × (0.6 + 0.4·vulnerability)
class         =  LOW <0.2 ≤ MODERATE <0.4 ≤ HIGH <0.6 ≤ VERY HIGH <0.8 ≤ EXTREME
```

Exposure and vulnerability are modifiers (0.6–1.0), so a low-exposure location never cancels a severe hazard.

## Components and units

| Component | Formula | Units / constants |
|---|---|---|
| Distance | haversine, R = 6371 km | inputs validated to WGS84 ranges |
| Wind | (wind / 200) × exp(−d / 150) | wind in **km/h**, d in km |
| Rainfall | steps at 50 / 100 / 200 / 300 mm | event total, mm |
| Surge | (0.5·wind + 0.3·coast + 0.2·elevation) × coast | coast = 1 − d_coast/100 km, elevation ceiling 50 m |
| Flood | 0.5·rainfall + 0.3·surge + 0.2·(1 − elev/100 m) | |
| Population vulnerability | density / 5000 | people/km², clamped to [0, 1] |

## Assumptions and limitations

- Constants (150 km wind decay, 200 km/h saturation, 100 km surge reach, weights) are hand-chosen for ranking, not fitted to observed damage. They have not been validated against past cyclone losses.
- Surge is a simple coastal proxy; it ignores bathymetry, tide and storm direction.
- When healthcare data is unavailable, healthcare vulnerability is treated as 0 (optimistic).
- The pre-generated `frontend/public/data/dashboard.json` was produced before the surge change; regenerate it with `python scripts/generate_dashboard_json.py` (needs Earth Engine) to reflect the current model.

## Suggested validation (not done yet)

Back-test on past Odisha cyclones (Phailin 2013, Hudhud 2014, Fani 2019) using IBTrACS tracks: compare the ranked districts with reported damage or casualties per district (e.g. rank correlation), and report it alongside the model constants.
