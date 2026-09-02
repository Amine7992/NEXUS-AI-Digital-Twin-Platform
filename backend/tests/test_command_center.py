import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


async def test_overview_requires_auth(client):
    resp = await client.get("/api/v1/command-center/overview")
    assert resp.status_code == 401


async def test_overview_reflects_seeded_demo_environment(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/command-center/overview")
    assert resp.status_code == 200
    body = resp.json()

    assert len(body["environments"]) == 1
    env = body["environments"][0]
    assert env["is_demo"] is True
    assert env["name"] == "Factory Demo"
    # 3 process objects + 4 machines + 5 MBC-04 sub-components + 1 sensor + 1 conveyor
    assert env["object_count"] == 14

    scores = body["scores"]
    assert scores["production"] == pytest.approx(87.3)
    assert scores["quality"] == pytest.approx(96.1)
    assert scores["energy"] == pytest.approx(82.4)
    assert scores["machines"] == pytest.approx((87.4 + 91.2 + 93.8 + 91.6) / 4)
    assert scores["system_health"] is not None

    assert len(body["alerts"]) == 2
    severities = {a["severity"] for a in body["alerts"]}
    assert severities == {"critical", "warning"}

    assert len(body["events"]) == 4
    assert body["simulation_status"] == "No simulations run yet"


async def test_ai_insight_degrades_gracefully_without_crashing(client):
    """Whether or not a local Ollama server is running in CI, the endpoint
    must respond 200 with an honest `available` flag — never fabricate."""
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/command-center/ai-insight")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["available"], bool)
    if not body["available"]:
        assert body["reason"]
