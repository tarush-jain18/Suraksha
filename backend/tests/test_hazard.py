import math

import pytest

from app.services.hazard import (
    calculate_combined_hazard,
    calculate_distance,
    calculate_flood_hazard,
    calculate_rainfall_hazard,
    calculate_surge_hazard,
    calculate_wind_hazard,
    validate_coordinates,
)

# Reference distances computed independently with pyproj's geodesic solver on a
# sphere of radius 6371 km (Geod(a=6371000, b=6371000).inv), in km.
KNOWN_DISTANCES = [
    ((20.2961, 85.8245), (19.8135, 85.8312), 53.667),  # Bhubaneswar → Puri
    ((20.2961, 85.8245), (22.5726, 88.3639), 364.893),  # Bhubaneswar → Kolkata
    ((20.3165, 86.6114), (17.6868, 83.2185), 461.210),  # Paradip → Visakhapatnam
]


@pytest.mark.parametrize("a,b,expected_km", KNOWN_DISTANCES)
def test_haversine_known_city_pairs(a, b, expected_km):
    assert calculate_distance(*a, *b) == pytest.approx(expected_km, abs=0.01)


def test_haversine_matches_pyproj_sphere():
    pyproj = pytest.importorskip("pyproj")
    geod = pyproj.Geod(a=6_371_000, b=6_371_000)
    for lat1, lon1, lat2, lon2 in [
        (17.0, 82.6, 21.5, 87.1),
        (19.8, 85.8, 19.81, 85.81),
        (-33.9, 18.4, 51.5, -0.1),
    ]:
        expected = geod.inv(lon1, lat1, lon2, lat2)[2] / 1000
        assert calculate_distance(lat1, lon1, lat2, lon2) == pytest.approx(expected, rel=1e-6)


def test_distance_properties():
    p, q = (19.8, 85.8), (21.0, 87.0)
    assert calculate_distance(*p, *p) == 0.0
    assert calculate_distance(*p, *q) == pytest.approx(calculate_distance(*q, *p))
    # one degree of latitude ≈ 111.2 km
    assert calculate_distance(0, 0, 1, 0) == pytest.approx(111.19, abs=0.01)
    # antipodes = half the circumference
    assert calculate_distance(0, 0, 0, 180) == pytest.approx(math.pi * 6371.0, rel=1e-9)


@pytest.mark.parametrize("lat,lon", [(500, 0), (-91, 0), (0, 181), (float("nan"), 0), (0, float("inf"))])
def test_invalid_coordinates_rejected(lat, lon):
    """Regression (SU-3): out-of-range coordinates used to produce a distance."""
    with pytest.raises(ValueError):
        calculate_distance(lat, lon, 0, 0)
    with pytest.raises(ValueError):
        validate_coordinates(lat, lon)


def test_wind_hazard_decays_with_distance():
    near = calculate_wind_hazard(19.8, 85.8, 150, 19.8, 85.8)
    mid = calculate_wind_hazard(19.8, 85.8, 150, 20.8, 85.8)
    far = calculate_wind_hazard(19.8, 85.8, 150, 23.8, 85.8)
    assert near == pytest.approx(0.75)  # 150 / 200 at the centre
    assert near > mid > far > 0


def test_wind_hazard_saturates_and_floors():
    assert calculate_wind_hazard(19.8, 85.8, 400, 19.8, 85.8) == 1.0
    assert calculate_wind_hazard(19.8, 85.8, -50, 19.8, 85.8) == 0.0


@pytest.mark.parametrize(
    "rain,expected", [(0, 0.1), (49.9, 0.1), (50, 0.3), (100, 0.6), (200, 0.8), (299, 0.8), (300, 1.0)]
)
def test_rainfall_hazard_steps(rain, expected):
    assert calculate_rainfall_hazard(rain) == expected


def test_surge_zero_far_inland():
    """Regression (SU-5): 500 km inland used to score 0.575 for a 150 km/h storm."""
    assert calculate_surge_hazard(150, 500, 0) == 0.0
    assert calculate_surge_hazard(150, 100, 0) == 0.0


def test_surge_unchanged_on_coastline():
    # On the coast the coastal gate is 1, so the original weighted sum applies.
    assert calculate_surge_hazard(150, 0, 0) == pytest.approx(0.5 * 0.75 + 0.3 + 0.2)


def test_surge_monotonic_in_distance_and_elevation():
    by_distance = [calculate_surge_hazard(150, d, 2) for d in (0, 10, 40, 80, 120)]
    assert by_distance == sorted(by_distance, reverse=True)
    by_elevation = [calculate_surge_hazard(150, 5, e) for e in (0, 10, 30, 60)]
    assert by_elevation == sorted(by_elevation, reverse=True)


def test_flood_and_combined_bounded():
    assert 0 <= calculate_flood_hazard(1.0, 1.0, -10) <= 1
    assert calculate_combined_hazard(1, 1, 1, 1) == pytest.approx(1.0)
    assert calculate_combined_hazard(0, 0, 0, 0) == 0.0
