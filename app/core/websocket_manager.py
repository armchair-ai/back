import logging
from typing import Any
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class WebSocketManager:
    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = {}

    async def connect(self, message_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.setdefault(message_id, set()).add(websocket)
        logger.info(
            f"WebSocket connected for message_id={message_id} "
            f"(active={len(self._connections[message_id])})"
        )

    def disconnect(self, message_id: int, websocket: WebSocket) -> None:
        connections = self._connections.get(message_id)
        if not connections:
            return
        connections.discard(websocket)
        if not connections:
            self._connections.pop(message_id, None)
        logger.info(f"WebSocket disconnected for message_id={message_id}")

    async def send_to_message(self, message_id: int, payload: dict[str, Any]) -> int:
        connections = list(self._connections.get(message_id, ()))
        if not connections:
            return 0

        sent = 0
        disconnected: list[WebSocket] = []
        for websocket in connections:
            try:
                await websocket.send_json(payload)
                sent += 1
            except Exception as exc:
                logger.warning(
                    f"Failed sending WebSocket message for message_id={message_id}: {exc}"
                )
                disconnected.append(websocket)

        for websocket in disconnected:
            self.disconnect(message_id, websocket)

        return sent


websocket_manager = WebSocketManager()
