"""Hazard components of the impact-risk model.

All functions return a dimensionless hazard score in [0, 1].

Units
-----
* wind speed: km/h (track points use ``wind_kmph``)
* distances: km
* elevation: metres above sea level
* rainfall: mm (event total)

These are transparent heuristics for ranking relative impact, not a physical
storm-surge or wind-field model. See docs/MODEL.md for the assumptions.
"""

import math

EARTH_RADIUS_KM = 6371.0

# Wind speed (km/h) at which the wind factor saturates at 1.0.
WIND_SATURATION_KMPH = 200.0
# e-folding distance of the wind hazard away from the cyclone centre (km).
WIND_DECAY_KM = 150.0
# Storm surge is a coastal phenomenon: beyond this distance from the coast
# the surge hazard is zero.
SURGE_MAX_INLAND_KM = 100.0
# Elevation above which surge (50 m) / flood (100 m) exposure is treated as zero.
SURGE_ELEVATION_CEILING_M = 50.0
FLOOD_ELEVATION_CEILING_M = 100.0


def _clamp01(value: float) -> float:
    return max(0.0, min(float(value), 1.0))


def validate_coordinates(latitude: float, longitude: float) -> None:
    """Raise ValueError unless (latitude, longitude) is a valid WGS84 coordinate."""
    if not (math.isfinite(latitude) and math.isfinite(longitude)):
        raise ValueError(f"Coordinates must be finite numbers, got ({latitude}, {longitude})")
    if not -90.0 <= latitude <= 90.0:
        raise ValueError(f"Latitude {latitude} is outside [-90, 90]")
    if not -180.0 <= longitude <= 180.0:
        raise ValueError(f"Longitude {longitude} is outside [-180, 180]")


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle (haversine) distance in km between two WGS84 points."""
    validate_coordinates(lat1, lon1)
    validate_coordinates(lat2, lon2)

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def calculate_wind_hazard(
    cyclone_lat: float,
    cyclone_lon: float,
    cyclone_wind: float,
    target_lat: float,
    target_lon: float,
) -> float:
    """Wind hazard at a target: (wind / 200 km/h) × exp(-distance / 150 km)."""
    distance = calculate_distance(cyclone_lat, cyclone_lon, target_lat, target_lon)
    decay = math.exp(-distance / WIND_DECAY_KM)
    hazard = (max(cyclone_wind, 0.0) / WIND_SATURATION_KMPH) * decay
    return round(_clamp01(hazard), 4)


def calculate_rainfall_hazard(rainfall_mm: float) -> float:
    """Step function of event rainfall (mm)."""
    if rainfall_mm < 50:
        return 0.1
    if rainfall_mm < 100:
        return 0.3
    if rainfall_mm < 200:
        return 0.6
    if rainfall_mm < 300:
        return 0.8
    return 1.0


def calculate_surge_hazard(
    wind_speed: float,
    distance_from_coast_km: float,
    elevation_m: float,
) -> float:
    """Storm-surge hazard, gated by distance from the coast.

    The original weighted sum (0.5·wind + 0.3·coast + 0.2·elevation) is kept,
    then multiplied by the coastal factor. On the coastline the result is
    unchanged; it falls linearly to zero at 100 km inland. Previously the
    wind term alone gave locations hundreds of km inland a surge hazard of up
    to 0.5.
    """
    wind_factor = _clamp01(wind_speed / WIND_SATURATION_KMPH)
    coast_factor = _clamp01(1.0 - distance_from_coast_km / SURGE_MAX_INLAND_KM)
    elevation_factor = _clamp01(1.0 - elevation_m / SURGE_ELEVATION_CEILING_M)

    weighted = 0.5 * wind_factor + 0.3 * coast_factor + 0.2 * elevation_factor
    return round(_clamp01(weighted * coast_factor), 4)


def calculate_flood_hazard(rainfall_hazard: float, surge_hazard: float, elevation_m: float) -> float:
    elevation_factor = _clamp01(1.0 - elevation_m / FLOOD_ELEVATION_CEILING_M)
    hazard = 0.5 * rainfall_hazard + 0.3 * surge_hazard + 0.2 * elevation_factor
    return round(_clamp01(hazard), 4)


def calculate_combined_hazard(
    wind_hazard: float,
    rainfall_hazard: float,
    surge_hazard: float,
    flood_hazard: float,
) -> float:
    hazard = 0.35 * wind_hazard + 0.20 * rainfall_hazard + 0.25 * surge_hazard + 0.20 * flood_hazard
    return round(_clamp01(hazard), 4)
