import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_role
from app.models.user import User, UserRole
from app.schemas.data_import import ImportRecord, ImportSummary
from app.services import data_import_service
from app.services.exceptions import InvalidOperation, NotFound

router = APIRouter(prefix="/environments", tags=["data-import"])

# Importing external data mutates the twin's metric history — same
# builder-role gate as creating/editing objects (see environments.py).
can_import = require_role(UserRole.admin, UserRole.manager, UserRole.engineer)

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5MB — generous for a metrics CSV, small enough to hold in memory


@router.post("/{environment_id}/import", response_model=ImportSummary, status_code=status.HTTP_201_CREATED)
async def import_data(
    environment_id: uuid.UUID,
    file: UploadFile,
    user: User = Depends(can_import),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File must be a .csv")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File exceeds 5MB limit")

    try:
        return await data_import_service.import_csv(
            db, environment_id, user.organization_id, user.id, file.filename, content
        )
    except NotFound as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except InvalidOperation as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/{environment_id}/imports", response_model=list[ImportRecord])
async def list_imports(
    environment_id: uuid.UUID,
    user: User = Depends(can_import),
    db: AsyncSession = Depends(get_db),
):
    return await data_import_service.list_imports(db, environment_id, user.organization_id)
