
from app.ai.response_parser import parse_response

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


def test_parse_response_extracts_confidence_and_strips_it():
    raw = "MBC-04 is overheating due to a likely sensor fault.\nConfidence: High"
    parsed = parse_response(raw)
    assert parsed.confidence == "high"
    assert parsed.answer == "MBC-04 is overheating due to a likely sensor fault."


def test_parse_response_handles_missing_confidence():
    parsed = parse_response("Not enough data to answer that.")
    assert parsed.confidence is None
    assert parsed.answer == "Not enough data to answer that."


def test_parse_response_case_insensitive():
    parsed = parse_response("Everything looks fine.\nconfidence: LOW")
    assert parsed.confidence == "low"


async def test_ask_requires_auth(client):
    resp = await client.post("/api/v1/ai/ask", json={"question": "What's wrong?"})
    assert resp.status_code == 401


async def test_ask_without_any_environment_reports_insufficient_data(client, db_session):
    from sqlalchemy import delete

    from app.models.environment import Environment

    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    # The registering org gets a demo environment automatically — remove it
    # to exercise the "nothing to reason about yet" path honestly.
    await db_session.execute(delete(Environment))
    await db_session.commit()

    resp = await client.post("/api/v1/ai/ask", json={"question": "What's wrong?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["available"] is False
    assert body["insufficient_data"] is True
    assert body["reason"]


async def test_ask_never_crashes_and_reports_data_used_when_available(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/ai/ask", json={"question": "Why is MBC-04 underperforming?"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["available"], bool)
    if body["available"]:
        assert body["answer"]
        assert body["data_used"]
        assert any("environment" in d for d in body["data_used"])
    else:
        assert body["reason"]


async def test_ask_returns_related_alert_when_question_names_it(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/ai/ask", json={"question": "Tell me about the MBC-04 temperature alert."}
    )
    assert resp.status_code == 200
    body = resp.json()
    titles = {a["title"] for a in body["related_alerts"]}
    assert "MBC-04 temperature trending above threshold" in titles


async def test_ask_accepts_conversation_history(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/ai/ask",
        json={
            "question": "And what about the sensor?",
            "history": [
                {"role": "user", "content": "What's the biggest issue right now?"},
                {"role": "assistant", "content": "MBC-04 is trending toward overheating."},
            ],
        },
    )
    assert resp.status_code == 200
