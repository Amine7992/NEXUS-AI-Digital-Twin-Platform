import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


async def test_register_creates_admin_user_and_session_cookie(client):
    resp = await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == REGISTER_PAYLOAD["email"]
    assert body["user"]["role"] == "admin"
    assert "nexus_session" in resp.cookies


async def test_register_duplicate_email_rejected(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    assert resp.status_code == 409


async def test_login_with_correct_credentials(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_PAYLOAD["email"], "password": REGISTER_PAYLOAD["password"]},
    )
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == REGISTER_PAYLOAD["email"]


async def test_login_with_wrong_password_rejected(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_PAYLOAD["email"], "password": "wrong-password"},
    )
    assert resp.status_code == 401


async def test_me_requires_authentication(client):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_me_returns_current_user_after_login(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 200
    assert resp.json()["email"] == REGISTER_PAYLOAD["email"]


async def test_logout_clears_session(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    logout_resp = await client.post("/api/v1/auth/logout")
    assert logout_resp.status_code == 204

    me_resp = await client.get("/api/v1/auth/me")
    assert me_resp.status_code == 401
