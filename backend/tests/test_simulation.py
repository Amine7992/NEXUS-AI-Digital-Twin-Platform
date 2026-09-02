import pytest

from app.simulation.engine import CategoryBaseline, Runner, ScenarioParameters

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


# --- Runner: pure, deterministic unit tests (no DB/HTTP) ---------------------


def test_runner_no_change_leaves_baseline_untouched():
    baseline = CategoryBaseline(production=80.0, quality=90.0, energy=70.0, machines=85.0)
    result = Runner.run(baseline, ScenarioParameters())

    assert result.simulated.production == 80.0
    assert result.simulated.quality == 90.0
    assert result.simulated.energy == 70.0
    assert result.simulated.machines == 85.0
    assert result.throughput_multiplier == 1.0
    assert result.energy_multiplier == 1.0
    assert result.estimated_cost_delta_pct == 0.0


def test_runner_is_deterministic_for_same_inputs():
    baseline = CategoryBaseline(production=80.0, quality=90.0, energy=70.0, machines=85.0)
    params = ScenarioParameters(production_speed_delta_pct=10, maintenance_frequency_delta_pct=5)

    first = Runner.run(baseline, params)
    second = Runner.run(baseline, params)

    assert first == second


def test_runner_speed_increase_raises_throughput_and_energy_but_hurts_quality():
    baseline = CategoryBaseline(production=80.0, quality=90.0, energy=70.0, machines=85.0)
    result = Runner.run(baseline, ScenarioParameters(production_speed_delta_pct=20))

    assert result.throughput_multiplier == 1.2
    assert result.simulated.production == 100.0  # clamped delta = +20
    assert result.simulated.quality < 90.0
    assert result.simulated.machines < 85.0
    assert result.simulated.energy < 70.0  # more consumption -> lower energy score
    assert result.estimated_cost_delta_pct > 0


def test_runner_clamps_scores_to_0_100_range():
    baseline = CategoryBaseline(production=95.0, quality=5.0, energy=50.0, machines=50.0)
    result = Runner.run(baseline, ScenarioParameters(production_speed_delta_pct=100))

    assert result.simulated.production == 100.0
    assert result.simulated.quality >= 0.0


def test_runner_handles_missing_baseline_categories():
    baseline = CategoryBaseline(production=None, quality=90.0, energy=None, machines=85.0)
    result = Runner.run(baseline, ScenarioParameters(production_speed_delta_pct=10))

    assert result.simulated.production is None
    assert result.simulated.energy is None
    assert result.simulated.quality is not None


def test_runner_maintenance_improves_quality_and_machines():
    baseline = CategoryBaseline(production=80.0, quality=90.0, energy=70.0, machines=85.0)
    result = Runner.run(baseline, ScenarioParameters(maintenance_frequency_delta_pct=10))

    assert result.simulated.quality > 90.0
    assert result.simulated.machines > 85.0


# --- API: create, run, list, fetch, delete -----------------------------------


@pytest.mark.asyncio
async def test_create_and_run_simulation_round_trip(client):
    env_id = await _register_and_get_env_id(client)

    create_resp = await client.post(
        f"/api/v1/environments/{env_id}/simulations",
        json={
            "name": "Speed +15%",
            "description": "What if we push the line 15% faster?",
            "parameters": {"production_speed_delta_pct": 15},
        },
    )
    assert create_resp.status_code == 201
    sim = create_resp.json()
    assert sim["latest_result"] is None

    run_resp = await client.post(f"/api/v1/simulations/{sim['id']}/run")
    assert run_resp.status_code == 200
    result = run_resp.json()
    assert result["throughput_multiplier"] == pytest.approx(1.15)
    assert "summary" in result

    detail_resp = await client.get(f"/api/v1/simulations/{sim['id']}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert len(detail["results"]) == 1
    assert detail["latest_result"]["id"] == result["id"]


@pytest.mark.asyncio
async def test_list_simulations_for_environment(client):
    env_id = await _register_and_get_env_id(client)
    await client.post(
        f"/api/v1/environments/{env_id}/simulations",
        json={"name": "Baseline check", "parameters": {}},
    )

    list_resp = await client.get(f"/api/v1/environments/{env_id}/simulations")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_delete_simulation(client):
    env_id = await _register_and_get_env_id(client)
    create_resp = await client.post(
        f"/api/v1/environments/{env_id}/simulations",
        json={"name": "Throwaway", "parameters": {}},
    )
    sim_id = create_resp.json()["id"]

    delete_resp = await client.delete(f"/api/v1/simulations/{sim_id}")
    assert delete_resp.status_code == 204

    get_resp = await client.get(f"/api/v1/simulations/{sim_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_simulation_requires_auth(client):
    resp = await client.get("/api/v1/environments/00000000-0000-0000-0000-000000000000/simulations")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_simulation_scoped_to_organization(client):
    env_id = await _register_and_get_env_id(client)
    create_resp = await client.post(
        f"/api/v1/environments/{env_id}/simulations",
        json={"name": "Org-scoped", "parameters": {}},
    )
    sim_id = create_resp.json()["id"]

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
    resp = await client.get(f"/api/v1/simulations/{sim_id}")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_command_center_reflects_simulation_count(client):
    env_id = await _register_and_get_env_id(client)
    create_resp = await client.post(
        f"/api/v1/environments/{env_id}/simulations",
        json={"name": "Counted", "parameters": {}},
    )
    await client.post(f"/api/v1/simulations/{create_resp.json()['id']}/run")

    overview = await client.get("/api/v1/command-center/overview")
    assert overview.status_code == 200
    assert overview.json()["simulation_status"] == "1 scenario run"


@pytest.mark.asyncio
async def test_viewer_role_cannot_create_or_run_simulations(client, db_session):
    from sqlalchemy import select

    from app.models.user import User, UserRole

    env_id = await _register_and_get_env_id(client)

    # No invite/role-management endpoint exists yet (Phase 16), so demote the
    # just-registered admin directly in the DB to exercise the guard — same
    # pattern as test_builder.py::test_viewer_role_cannot_edit.
    user = (await db_session.execute(select(User).where(User.email == REGISTER_PAYLOAD["email"]))).scalar_one()
    user.role = UserRole.viewer
    await db_session.commit()

    resp = await client.post(
        f"/api/v1/environments/{env_id}/simulations", json={"name": "Blocked", "parameters": {}}
    )
    assert resp.status_code == 403

    # Read access is still fine for a viewer.
    resp = await client.get(f"/api/v1/environments/{env_id}/simulations")
    assert resp.status_code == 200
