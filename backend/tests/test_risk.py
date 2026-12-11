import pytest

from app.services.risk_engine import calculate_risk_score, classify_risk
from app.services.vulnerability import (
    calculate_agriculture_vulnerability,
    calculate_combined_vulnerability,
    calculate_healthcare_vulnerability,
    calculate_infrastructure_vulnerability,
    calculate_population_vulnerability,
)


@pytest.mark.parametrize(
    "score,label",
    [
        (0.0, "LOW"),
        (0.199, "LOW"),
        (0.2, "MODERATE"),
        (0.399, "MODERATE"),
        (0.4, "HIGH"),
        (0.599, "HIGH"),
        (0.6, "VERY HIGH"),
        (0.799, "VERY HIGH"),
        (0.8, "EXTREME"),
        (1.0, "EXTREME"),
    ],
)
def test_classify_risk_thresholds(score, label):
    assert classify_risk(score) == label


def test_risk_score_modifiers():
    # exposure and vulnerability scale hazard between 0.36x and 1x
    assert calculate_risk_score(1.0, 1.0, 1.0) == 1.0
    assert calculate_risk_score(1.0, 0.0, 0.0) == pytest.approx(0.36)
    assert calculate_risk_score(0.0, 1.0, 1.0) == 0.0


def test_risk_score_clamps_inputs():
    assert calculate_risk_score(5.0, 5.0, 5.0) == 1.0
    assert calculate_risk_score(-1.0, 0.5, 0.5) == 0.0


def test_risk_score_monotonic_in_hazard():
    values = [calculate_risk_score(h, 0.5, 0.5) for h in (0.1, 0.3, 0.5, 0.7, 0.9)]
    assert values == sorted(values)


@pytest.mark.parametrize(
    "fn,value",
    [
        (calculate_population_vulnerability, -100),
        (calculate_infrastructure_vulnerability, -5),
        (calculate_agriculture_vulnerability, -20),
    ],
)
def test_vulnerability_never_negative(fn, value):
    """Regression (SU-4): negative inputs produced negative scores."""
    assert fn(value) == 0.0


def test_vulnerability_saturates():
    assert calculate_population_vulnerability(10_000) == 1.0
    assert calculate_population_vulnerability(2_500) == 0.5
    assert calculate_infrastructure_vulnerability(500) == 1.0
    assert calculate_agriculture_vulnerability(150) == 1.0


def test_healthcare_vulnerability():
    assert calculate_healthcare_vulnerability(100) == 0.0
    assert calculate_healthcare_vulnerability(25) == 0.75
    assert calculate_healthcare_vulnerability(-10) == 1.0
    assert calculate_healthcare_vulnerability(50, "unavailable") == 0.0


def test_combined_vulnerability_weights():
    assert calculate_combined_vulnerability(1, 1, 1, 1) == 1.0
    assert calculate_combined_vulnerability(1, 0, 0, 0) == 0.35
