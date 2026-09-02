"""In-process WebSocket connection registry, keyed by environment.

Per docs/architecture.md: a single FastAPI process and direct WebSocket
delivery, no broker — this in-memory registry is the whole mechanism. If
NEXUS ever runs multiple backend processes, this is the seam where a
broker-backed pub/sub would replace it without touching callers.
"""
import uuid

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[uuid.UUID, set[WebSocket]] = {}

    def connect(self, environment_id: uuid.UUID, websocket: WebSocket) -> None:
        self._connections.setdefault(environment_id, set()).add(websocket)

    def disconnect(self, environment_id: uuid.UUID, websocket: WebSocket) -> None:
        connections = self._connections.get(environment_id)
        if not connections:
            return
        connections.discard(websocket)
        if not connections:
            del self._connections[environment_id]

    async def broadcast(self, environment_id: uuid.UUID, message: dict) -> None:
        connections = self._connections.get(environment_id)
        if not connections:
            return
        dead: list[WebSocket] = []
        for ws in connections:
            try:
                await ws.send_json(message)
            except Exception:  # noqa: BLE001 — a dead/closing socket shouldn't break the broadcast to others
                dead.append(ws)
        for ws in dead:
            connections.discard(ws)


manager = ConnectionManager()
