import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.simulation import (
    SimulationCreate,
    SimulationDetail,
    SimulationResultResponse,
    SimulationSummary,
)
from app.services import simulation_service
from app.services.exceptions import NotFound

router = APIRouter(tags=["simulation"])

# Running/deleting a scenario never touches the twin itself (see
# simulation_service.run_simulation — it only reads category scores), so this
# is scoped to every role except the strictly-read-only viewer, rather than
# environments.py's narrower builder-only can_edit.
can_simulate = require_role(UserRole.admin, UserRole.manager, UserRole.engineer, UserRole.analyst)


@router.get("/environments/{environment_id}/simulations", response_model=list[SimulationSummary])
async def list_simulations(
    environment_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await simulation_service.list_simulations(db, environment_id, user.organization_id)


@router.post(
    "/environments/{environment_id}/simulations",
    response_model=SimulationSummary,
    status_code=status.HTTP_201_CREATED,
)
async def create_simulation(
    environment_id: uuid.UUID,
    data: SimulationCreate,
    user: User = Depends(can_simulate),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await simulation_service.create_simulation(
            db, environment_id, user.organization_id, user.id, data
        )
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/simulations/{simulation_id}", response_model=SimulationDetail)
async def get_simulation(
    simulation_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await simulation_service.get_simulation_detail(db, simulation_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/simulations/{simulation_id}/run", response_model=SimulationResultResponse)
async def run_simulation(
    simulation_id: uuid.UUID,
    user: User = Depends(can_simulate),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await simulation_service.run_simulation(db, simulation_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/simulations/{simulation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_simulation(
    simulation_id: uuid.UUID,
    user: User = Depends(can_simulate),
    db: AsyncSession = Depends(get_db),
):
    try:
        await simulation_service.delete_simulation(db, simulation_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
