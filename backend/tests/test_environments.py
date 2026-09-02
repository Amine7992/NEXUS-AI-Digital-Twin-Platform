import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


async def _register_and_get_environment_id(client) -> str:
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/environments")
    return resp.json()[0]["id"]


async def test_list_environments_requires_auth(client):
    resp = await client.get("/api/v1/environments")
    assert resp.status_code == 401


async def test_list_environments_returns_seeded_demo(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/environments")
    assert resp.status_code == 200
    envs = resp.json()
    assert len(envs) == 1
    assert envs[0]["name"] == "Factory Demo"


async def test_get_environment_detail_includes_object_hierarchy(client):
    env_id = await _register_and_get_environment_id(client)
    resp = await client.get(f"/api/v1/environments/{env_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == env_id
    assert len(body["objects"]) == 14

    mbc04 = next(o for o in body["objects"] if o["name"] == "Machine MBC-04")
    children = [o for o in body["objects"] if o["parent_id"] == mbc04["id"]]
    assert len(children) == 5
    assert {c["name"] for c in children} == {
        "MBC-04 Motor",
        "MBC-04 Sensor",
        "MBC-04 Controller",
        "MBC-04 Conveyor",
        "MBC-04 Production Unit",
    }


async def test_get_environment_detail_unknown_id_is_404(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/environments/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


async def test_get_object_detail_includes_metrics_and_alerts(client):
    env_id = await _register_and_get_environment_id(client)
    env_resp = await client.get(f"/api/v1/environments/{env_id}")
    mbc04 = next(o for o in env_resp.json()["objects"] if o["name"] == "Machine MBC-04")

    resp = await client.get(f"/api/v1/environments/objects/{mbc04['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "critical"
    metric_keys = {m["key"] for m in body["metrics"]}
    assert metric_keys == {"efficiency", "temperature"}
    assert len(body["alerts"]) == 1
    assert body["alerts"][0]["severity"] == "critical"


async def test_object_ai_analysis_degrades_gracefully(client):
    env_id = await _register_and_get_environment_id(client)
    env_resp = await client.get(f"/api/v1/environments/{env_id}")
    mbc04 = next(o for o in env_resp.json()["objects"] if o["name"] == "Machine MBC-04")

    resp = await client.get(f"/api/v1/environments/objects/{mbc04['id']}/ai-analysis")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["available"], bool)
    if not body["available"]:
        assert body["reason"]


async def test_object_detail_scoped_to_organization(client):
    """A user from a different org must not be able to fetch this object."""
    env_id = await _register_and_get_environment_id(client)
    env_resp = await client.get(f"/api/v1/environments/{env_id}")
    mbc04 = next(o for o in env_resp.json()["objects"] if o["name"] == "Machine MBC-04")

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
    resp = await client.get(f"/api/v1/environments/objects/{mbc04['id']}")
    assert resp.status_code == 404
