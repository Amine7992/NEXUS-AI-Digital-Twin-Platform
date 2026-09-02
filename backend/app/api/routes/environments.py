import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User, UserRole
from app.repositories.environment_repository import EnvironmentRepository
from app.schemas.command_center import EnvironmentSummary
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentDetail,
    EnvironmentObjectCreate,
    EnvironmentObjectNode,
    EnvironmentObjectUpdate,
    ObjectAIAnalysis,
    ObjectDetail,
)
from app.services import environment_service
from app.services.exceptions import InvalidOperation, NotFound

router = APIRouter(prefix="/environments", tags=["environments"])

# Building/editing a twin is a builder-role action — viewers and analysts get
# read-only access to everything above this line in the file.
can_edit = require_role(UserRole.admin, UserRole.manager, UserRole.engineer)


@router.get("", response_model=list[EnvironmentSummary])
async def list_environments(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    repo = EnvironmentRepository(db)
    environments = await repo.list_for_organization(user.organization_id)
    summaries = []
    for env in environments:
        objects = await repo.list_objects(env.id)
        summaries.append(
            EnvironmentSummary(
                id=env.id, name=env.name, type=env.type, is_demo=env.is_demo, object_count=len(objects)
            )
        )
    return summaries


@router.post("", response_model=EnvironmentDetail, status_code=status.HTTP_201_CREATED)
async def create_environment(
    data: EnvironmentCreate,
    user: User = Depends(can_edit),
    db: AsyncSession = Depends(get_db),
):
    return await environment_service.create_environment(db, user.organization_id, data)


@router.get("/{environment_id}", response_model=EnvironmentDetail)
async def get_environment(
    environment_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await environment_service.get_environment_detail(db, environment_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.delete("/{environment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_environment(
    environment_id: uuid.UUID,
    user: User = Depends(can_edit),
    db: AsyncSession = Depends(get_db),
):
    try:
        await environment_service.delete_environment(db, environment_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post(
    "/{environment_id}/objects", response_model=EnvironmentObjectNode, status_code=status.HTTP_201_CREATED
)
async def create_object(
    environment_id: uuid.UUID,
    data: EnvironmentObjectCreate,
    user: User = Depends(can_edit),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await environment_service.create_object(db, environment_id, user.organization_id, data)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except InvalidOperation as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/objects/{object_id}", response_model=ObjectDetail)
async def get_object(
    object_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await environment_service.get_object_detail(db, object_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.get("/objects/{object_id}/ai-analysis", response_model=ObjectAIAnalysis)
async def get_object_ai_analysis(
    object_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await environment_service.generate_object_ai_analysis(db, object_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.patch("/objects/{object_id}", response_model=EnvironmentObjectNode)
async def update_object(
    object_id: uuid.UUID,
    data: EnvironmentObjectUpdate,
    user: User = Depends(can_edit),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await environment_service.update_object(db, object_id, user.organization_id, data)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except InvalidOperation as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.delete("/objects/{object_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_object(
    object_id: uuid.UUID,
    user: User = Depends(can_edit),
    db: AsyncSession = Depends(get_db),
):
    try:
        await environment_service.delete_object(db, object_id, user.organization_id)
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
