import io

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


def _csv_file(content: str, name: str = "metrics.csv"):
    return {"file": (name, io.BytesIO(content.encode("utf-8")), "text/csv")}


async def test_import_requires_auth(client):
    resp = await client.post(
        "/api/v1/environments/00000000-0000-0000-0000-000000000000/import",
        files=_csv_file("object_name,key,value\n"),
    )
    assert resp.status_code == 401


async def test_import_valid_rows(client):
    env_id = await _register_and_get_env_id(client)
    csv_content = (
        "object_name,key,value,unit\n"
        "Machine MBC-04,efficiency,93.2,%\n"
        "Machine MBC-04,temperature,61.5,C\n"
    )
    resp = await client.post(f"/api/v1/environments/{env_id}/import", files=_csv_file(csv_content))
    assert resp.status_code == 201
    body = resp.json()
    assert body["rows_imported"] == 2
    assert body["rows_skipped"] == 0
    assert body["skipped_rows"] == []

    detail = (await client.get(f"/api/v1/environments/{env_id}")).json()
    mbc04 = next(o for o in detail["objects"] if o["name"] == "Machine MBC-04")
    series = await client.get(f"/api/v1/analytics/objects/{mbc04['id']}/series/efficiency")
    assert series.json()["points"][-1]["value"] == 93.2


async def test_import_reports_skipped_rows(client):
    env_id = await _register_and_get_env_id(client)
    csv_content = (
        "object_name,key,value\n"
        "Nonexistent Machine,efficiency,90\n"
        "Machine MBC-04,efficiency,not-a-number\n"
        "Machine MBC-04,efficiency,88.1\n"
    )
    resp = await client.post(f"/api/v1/environments/{env_id}/import", files=_csv_file(csv_content))
    body = resp.json()
    assert body["rows_imported"] == 1
    assert body["rows_skipped"] == 2
    reasons = [r["reason"] for r in body["skipped_rows"]]
    assert any("Unknown object" in r for r in reasons)
    assert any("not a number" in r for r in reasons)


async def test_import_rejects_missing_columns(client):
    env_id = await _register_and_get_env_id(client)
    resp = await client.post(
        f"/api/v1/environments/{env_id}/import", files=_csv_file("foo,bar\n1,2\n")
    )
    assert resp.status_code == 400


async def test_import_rejects_non_csv_extension(client):
    env_id = await _register_and_get_env_id(client)
    resp = await client.post(
        f"/api/v1/environments/{env_id}/import", files=_csv_file("object_name,key,value\n", "data.txt")
    )
    assert resp.status_code == 400


async def test_import_unknown_environment_is_404(client):
    await _register_and_get_env_id(client)
    resp = await client.post(
        "/api/v1/environments/00000000-0000-0000-0000-000000000000/import",
        files=_csv_file("object_name,key,value\n"),
    )
    assert resp.status_code == 404


async def test_list_imports_history(client):
    env_id = await _register_and_get_env_id(client)
    await client.post(
        f"/api/v1/environments/{env_id}/import",
        files=_csv_file("object_name,key,value\nMachine MBC-04,efficiency,80\n"),
    )
    resp = await client.get(f"/api/v1/environments/{env_id}/imports")
    assert resp.status_code == 200
    history = resp.json()
    assert len(history) == 1
    assert history[0]["rows_imported"] == 1
