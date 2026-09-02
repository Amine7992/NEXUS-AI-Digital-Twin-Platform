"""Unit tests for `get_current_user_ws` — the auth logic a WebSocket route
depends on. A full live-socket test (TestClient.websocket_connect, combined
with the app's lifespan and Windows' ProactorEventLoop) proved unreliable in
this environment; the auth *decision* is what's actually novel here, so it's
tested directly rather than through a flaky live handshake. The route itself
reuses EnvironmentRepository.get for org-scoping, already covered by
test_environments.py's cross-organization tests.
"""
import pytest
from starlette.websockets import WebSocket

from app.core.deps import get_current_user_ws

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}


def _make_websocket(cookie_header: str | None) -> WebSocket:
    headers = [(b"cookie", cookie_header.encode())] if cookie_header else []
    scope = {"type": "websocket", "headers": headers, "query_string": b"", "path": "/", "client": None}
    return WebSocket(scope, receive=None, send=None)  # type: ignore[arg-type]


async def test_get_current_user_ws_returns_none_without_cookie(db_session):
    user = await get_current_user_ws(_make_websocket(None), db_session)
    assert user is None


async def test_get_current_user_ws_returns_none_for_invalid_token(db_session):
    user = await get_current_user_ws(_make_websocket("nexus_session=not-a-real-token"), db_session)
    assert user is None


async def test_get_current_user_ws_returns_user_for_valid_session(client, db_session):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    token = client.cookies.get("nexus_session")
    assert token is not None

    user = await get_current_user_ws(_make_websocket(f"nexus_session={token}"), db_session)
    assert user is not None
    assert user.email == REGISTER_PAYLOAD["email"]
