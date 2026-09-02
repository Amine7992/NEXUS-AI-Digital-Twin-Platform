import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


async def _register_and_get_ids(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env_resp = await client.get("/api/v1/environments")
    env_id = env_resp.json()[0]["id"]
    detail = (await client.get(f"/api/v1/environments/{env_id}")).json()
    mbc04 = next(o for o in detail["objects"] if o["name"] == "Machine MBC-04")
    return env_id, mbc04["id"]


async def test_summary_requires_auth(client):
    resp = await client.get(
        "/api/v1/analytics/environments/00000000-0000-0000-0000-000000000000/summary"
    )
    assert resp.status_code == 401


async def test_summary_returns_kpis_distribution_and_timeline(client):
    env_id, _ = await _register_and_get_ids(client)
    resp = await client.get(f"/api/v1/analytics/environments/{env_id}/summary")
    assert resp.status_code == 200
    body = resp.json()

    assert body["kpis"]["production"] == pytest.approx(87.3)
    assert len(body["machine_efficiency_distribution"]) == 4
    assert len(body["temperature_vs_efficiency"]) == 4
    # 2 alerts + 4 events, newest first
    assert len(body["anomaly_timeline"]) == 6
    kinds = {e["kind"] for e in body["anomaly_timeline"]}
    assert kinds == {"alert", "event"}
    timestamps = [e["created_at"] for e in body["anomaly_timeline"]]
    assert timestamps == sorted(timestamps, reverse=True)


async def test_summary_unknown_environment_is_404(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get(
        "/api/v1/analytics/environments/00000000-0000-0000-0000-000000000000/summary"
    )
    assert resp.status_code == 404


async def test_series_returns_full_48h_history_ending_at_current_value(client):
    _, mbc04_id = await _register_and_get_ids(client)
    resp = await client.get(f"/api/v1/analytics/objects/{mbc04_id}/series/efficiency")
    assert resp.status_code == 200
    body = resp.json()
    assert body["object_name"] == "Machine MBC-04"
    assert body["unit"] == "%"
    assert len(body["points"]) == 49
    # ascending by time
    times = [p["recorded_at"] for p in body["points"]]
    assert times == sorted(times)
    # last point matches the "current" value used elsewhere (Command Center, alerts)
    assert body["points"][-1]["value"] == pytest.approx(91.6)


async def test_series_hours_filter_narrows_window(client):
    _, mbc04_id = await _register_and_get_ids(client)
    resp = await client.get(
        f"/api/v1/analytics/objects/{mbc04_id}/series/temperature", params={"hours": 6}
    )
    assert resp.status_code == 200
    points = resp.json()["points"]
    assert 1 <= len(points) <= 7


async def test_series_temperature_shows_the_alerted_rise(client):
    """MBC-04's temperature alert says it rose over the last 2 hours — the
    underlying series must actually show that, not just a flat random walk."""
    _, mbc04_id = await _register_and_get_ids(client)
    resp = await client.get(f"/api/v1/analytics/objects/{mbc04_id}/series/temperature")
    points = resp.json()["points"]
    early_avg = sum(p["value"] for p in points[:20]) / 20
    assert points[-1]["value"] > early_avg + 3


async def test_series_unknown_object_is_404(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get(
        "/api/v1/analytics/objects/00000000-0000-0000-0000-000000000000/series/efficiency"
    )
    assert resp.status_code == 404


async def test_series_scoped_to_organization(client):
    _, mbc04_id = await _register_and_get_ids(client)
    await client.post("/api/v1/auth/logout")
    await client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Other Org",
            "full_name": "Bob",
            "email": "bob@other-org.io",
            "password": "correct-horse-battery",
        },
    )
    resp = await client.get(f"/api/v1/analytics/objects/{mbc04_id}/series/efficiency")
    assert resp.status_code == 404
