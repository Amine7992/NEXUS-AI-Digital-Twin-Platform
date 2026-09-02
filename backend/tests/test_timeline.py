import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


async def _register_and_get_env_id(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env_resp = await client.get("/api/v1/environments")
    return env_resp.json()[0]["id"]


async def test_timeline_requires_auth(client):
    resp = await client.get("/api/v1/timeline")
    assert resp.status_code == 401


async def test_timeline_returns_alerts_and_events_newest_first(client):
    await _register_and_get_env_id(client)
    resp = await client.get("/api/v1/timeline")
    assert resp.status_code == 200
    entries = resp.json()["entries"]
    assert len(entries) == 6  # 2 alerts + 4 events, matching demo seed
    kinds = {e["kind"] for e in entries}
    assert kinds == {"alert", "event"}
    timestamps = [e["created_at"] for e in entries]
    assert timestamps == sorted(timestamps, reverse=True)


async def test_timeline_filters_by_kind(client):
    await _register_and_get_env_id(client)
    resp = await client.get("/api/v1/timeline", params={"kind": "alert"})
    entries = resp.json()["entries"]
    assert len(entries) == 2
    assert all(e["kind"] == "alert" for e in entries)


async def test_timeline_filters_by_severity(client):
    await _register_and_get_env_id(client)
    resp = await client.get("/api/v1/timeline", params={"severity": "critical"})
    entries = resp.json()["entries"]
    assert len(entries) == 1
    assert entries[0]["severity"] == "critical"


async def test_timeline_filters_by_environment(client):
    env_id = await _register_and_get_env_id(client)
    resp = await client.get("/api/v1/timeline", params={"environment_id": env_id})
    assert resp.status_code == 200
    assert len(resp.json()["entries"]) == 6


async def test_timeline_unknown_environment_is_404(client):
    await _register_and_get_env_id(client)
    resp = await client.get(
        "/api/v1/timeline", params={"environment_id": "00000000-0000-0000-0000-000000000000"}
    )
    assert resp.status_code == 404


async def test_resolve_alert(client):
    await _register_and_get_env_id(client)
    timeline = (await client.get("/api/v1/timeline", params={"kind": "alert"})).json()["entries"]
    alert_id = timeline[0]["id"]
    assert timeline[0]["is_resolved"] is False

    resp = await client.patch(f"/api/v1/timeline/alerts/{alert_id}/resolve")
    assert resp.status_code == 200
    assert resp.json()["is_resolved"] is True

    # Command Center's unresolved-alerts list no longer includes it.
    overview = await client.get("/api/v1/command-center/overview")
    assert alert_id not in [a["id"] for a in overview.json()["alerts"]]


async def test_resolve_unknown_alert_is_404(client):
    await _register_and_get_env_id(client)
    resp = await client.patch(
        "/api/v1/timeline/alerts/00000000-0000-0000-0000-000000000000/resolve"
    )
    assert resp.status_code == 404


async def test_timeline_scoped_to_organization(client):
    await _register_and_get_env_id(client)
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
    resp = await client.get("/api/v1/timeline")
    assert resp.status_code == 200
    assert len(resp.json()["entries"]) == 6  # Other org gets its own fresh demo seed
