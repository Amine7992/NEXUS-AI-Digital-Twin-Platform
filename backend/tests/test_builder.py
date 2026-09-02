import pytest

pytestmark = pytest.mark.asyncio

REGISTER_PAYLOAD = {
    "organization_name": "Acme Manufacturing",
    "full_name": "Ada Lovelace",
    "email": "ada@acme-mfg.io",
    "password": "correct-horse-battery",
}

VIEWER_PAYLOAD = {
    "organization_name": "Beta Corp",
    "full_name": "Vic Viewer",
    "email": "vic@beta-corp.io",
    "password": "correct-horse-battery",
}


async def test_create_environment_seeds_template_objects(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post(
        "/api/v1/environments", json={"name": "New Hospital Wing", "type": "hospital"}
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "New Hospital Wing"
    assert body["is_demo"] is False
    names = {o["name"] for o in body["objects"]}
    assert "MRI Scanner" in names


async def test_create_environment_custom_type_starts_blank(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    resp = await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    assert resp.status_code == 201
    assert resp.json()["objects"] == []


async def test_add_object_to_environment(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    ).json()

    resp = await client.post(
        f"/api/v1/environments/{env['id']}/objects",
        json={"name": "New Machine", "type": "machine", "position_x": 1.5},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "New Machine"
    assert body["position_x"] == 1.5
    assert body["status"] == "operational"


async def test_update_object_rename_and_move(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    ).json()
    obj = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "Sensor A", "type": "sensor"}
        )
    ).json()

    resp = await client.patch(
        f"/api/v1/environments/objects/{obj['id']}",
        json={"name": "Renamed Sensor", "position_x": 3.0, "status": "warning"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["name"] == "Renamed Sensor"
    assert body["position_x"] == 3.0
    assert body["status"] == "warning"
    assert body["type"] == "sensor"  # untouched field preserved


async def test_update_object_can_connect_to_parent(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    ).json()
    parent = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "Machine", "type": "machine"}
        )
    ).json()
    child = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "Motor", "type": "equipment"}
        )
    ).json()

    resp = await client.patch(
        f"/api/v1/environments/objects/{child['id']}", json={"parent_id": parent["id"]}
    )
    assert resp.status_code == 200
    assert resp.json()["parent_id"] == parent["id"]


async def test_update_object_rejects_self_parent_cycle(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    ).json()
    a = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "A", "type": "equipment"}
        )
    ).json()
    b = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "B", "type": "equipment"}
        )
    ).json()

    # B's parent is A
    await client.patch(f"/api/v1/environments/objects/{b['id']}", json={"parent_id": a["id"]})
    # Now try to make A's parent B — a cycle
    resp = await client.patch(f"/api/v1/environments/objects/{a['id']}", json={"parent_id": b["id"]})
    assert resp.status_code == 400


async def test_delete_object(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Blank Canvas", "type": "custom"})
    ).json()
    obj = (
        await client.post(
            f"/api/v1/environments/{env['id']}/objects", json={"name": "Temp", "type": "equipment"}
        )
    ).json()

    resp = await client.delete(f"/api/v1/environments/objects/{obj['id']}")
    assert resp.status_code == 204

    resp = await client.get(f"/api/v1/environments/objects/{obj['id']}")
    assert resp.status_code == 404


async def test_delete_environment_cascades_objects(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env = (
        await client.post("/api/v1/environments", json={"name": "Factory X", "type": "factory"})
    ).json()

    resp = await client.delete(f"/api/v1/environments/{env['id']}")
    assert resp.status_code == 204

    resp = await client.get(f"/api/v1/environments/{env['id']}")
    assert resp.status_code == 404


async def test_viewer_role_cannot_edit(client, db_session):
    from sqlalchemy import select

    from app.models.user import User, UserRole

    await client.post("/api/v1/auth/register", json=VIEWER_PAYLOAD)

    # No invite/role-management endpoint exists yet (Phase 16), so demote
    # the just-registered admin directly in the DB to exercise the guard.
    user = (await db_session.execute(select(User).where(User.email == VIEWER_PAYLOAD["email"]))).scalar_one()
    user.role = UserRole.viewer
    await db_session.commit()

    resp = await client.post("/api/v1/environments", json={"name": "Factory Y", "type": "factory"})
    assert resp.status_code == 403

    # Read access is still fine for a viewer.
    resp = await client.get("/api/v1/environments")
    assert resp.status_code == 200


async def test_create_object_rejects_parent_from_another_environment(client):
    await client.post("/api/v1/auth/register", json=REGISTER_PAYLOAD)
    env_a = (
        await client.post("/api/v1/environments", json={"name": "Env A", "type": "custom"})
    ).json()
    env_b = (
        await client.post("/api/v1/environments", json={"name": "Env B", "type": "custom"})
    ).json()
    obj_in_a = (
        await client.post(
            f"/api/v1/environments/{env_a['id']}/objects", json={"name": "A1", "type": "equipment"}
        )
    ).json()

    resp = await client.post(
        f"/api/v1/environments/{env_b['id']}/objects",
        json={"name": "B1", "type": "equipment", "parent_id": obj_in_a["id"]},
    )
    assert resp.status_code == 400
