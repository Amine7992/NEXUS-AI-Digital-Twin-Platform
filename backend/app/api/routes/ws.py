import uuid

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user_ws
from app.models.user import User
from app.repositories.environment_repository import EnvironmentRepository
from app.websocket.manager import manager

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/environments/{environment_id}")
async def environment_telemetry(
    websocket: WebSocket,
    environment_id: uuid.UUID,
    user: User | None = Depends(get_current_user_ws),
    db: AsyncSession = Depends(get_db),
):
    await websocket.accept()

    if user is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Not authenticated")
        return

    env = await EnvironmentRepository(db).get(environment_id, user.organization_id)
    if env is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION, reason="Environment not found")
        return

    manager.connect(environment_id, websocket)
    try:
        while True:
            # Clients don't send anything meaningful — this just blocks until
            # the socket closes, which is what raises WebSocketDisconnect.
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(environment_id, websocket)
