"""API validation and access control. External data sources are not called:
the tests either stop at validation/auth or replace the pipeline with fakes."""

import pytest

import app.api.cyclone as cyclone_api


@pytest.fixture
def fake_dispatch(monkeypatch):
    calls = []
    monkeypatch.setattr(
        cyclone_api,
        "get_authority_advisory",
        lambda **kw: {"advisory": {}, "warning": {"warning_level": "WARNING"}, "target": {}},
    )

    def dispatch(*args, **kwargs):
        calls.append((args, kwargs))
        return {"dispatch_mode": "mock", "authority_count": 1}

    monkeypatch.setattr(cyclone_api, "dispatch_authority_advisory", dispatch)
    return calls


def test_health(client):
    assert client.get("/health").json()["status"] == "healthy"


def test_dispatch_disabled_without_configured_key(client, fake_dispatch):
    r = client.post("/api/cyclones/CY001/dispatch?hours=36")
    assert r.status_code == 503
    assert fake_dispatch == []


def test_dispatch_requires_valid_key(client, admin_key, fake_dispatch):
    """Regression (SU-1): anyone could trigger a dispatch."""
    assert client.post("/api/cyclones/CY001/dispatch?hours=36").status_code == 401
    r = client.post("/api/cyclones/CY001/dispatch?hours=36", headers={"X-Admin-Key": "wrong"})
    assert r.status_code == 401
    assert fake_dispatch == []


def test_dispatch_with_key_runs(client, admin_key, fake_dispatch):
    r = client.post("/api/cyclones/CY001/dispatch?hours=36", headers={"X-Admin-Key": admin_key})
    assert r.status_code == 200, r.text
    assert len(fake_dispatch) == 1


def test_dispatch_validates_hours_after_auth(client, admin_key, fake_dispatch):
    r = client.post("/api/cyclones/CY001/dispatch?hours=7", headers={"X-Admin-Key": admin_key})
    assert r.status_code == 400
    assert fake_dispatch == []


def test_monitor_status_is_read_only(client, monkeypatch):
    """Regression (SU-2): GET ?action=start|stop changed server state."""
    started = []
    monkeypatch.setattr(cyclone_api, "start_monitor", lambda: started.append(1))
    monkeypatch.setattr(cyclone_api, "stop_monitor", lambda: started.append(0))
    monkeypatch.setattr(cyclone_api, "get_monitor_status", lambda: {"running": False})

    assert client.get("/api/cyclones/CY001/monitor?action=status").status_code == 200
    assert client.get("/api/cyclones/CY001/monitor").status_code == 200
    assert client.get("/api/cyclones/CY001/monitor?action=start").status_code == 405
    assert client.get("/api/cyclones/CY001/monitor?action=stop").status_code == 405
    assert started == []


def test_monitor_control_requires_key(client, admin_key, monkeypatch):
    async def fake_start():
        return {"running": True}

    monkeypatch.setattr(cyclone_api, "start_monitor", fake_start)
    assert client.post("/api/cyclones/CY001/monitor/start").status_code == 401
    r = client.post("/api/cyclones/CY001/monitor/start", headers={"X-Admin-Key": admin_key})
    assert r.status_code == 200
    assert r.json()["monitor"] == {"running": True}
    r = client.post("/api/cyclones/CY001/monitor/explode", headers={"X-Admin-Key": admin_key})
    assert r.status_code == 400


@pytest.mark.parametrize(
    "path",
    [
        "/api/cyclones/CY001/impact/12?latitude=500",
        "/api/cyclones/CY001/impact/12?longitude=-200",
        "/api/cyclones/CY001/forecast?latitude=91",
        "/api/risk/CY001?latitude=95&longitude=85",
        "/api/cyclones/current/odisha-impact?latitude=-120",
    ],
)
def test_out_of_range_coordinates_return_422(client, path):
    assert client.get(path).status_code == 422


def test_unsupported_forecast_hour(client):
    r = client.get("/api/cyclones/CY001/impact/7")
    assert r.status_code == 400
    assert r.json()["detail"]["allowed_hours"] == [6, 12, 18, 24, 30, 36]


def test_unknown_cyclone_returns_404(client):
    assert client.get("/api/cyclones/NOPE/impact/12").status_code == 404
