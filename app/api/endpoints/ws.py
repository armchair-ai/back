from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.websocket_manager import websocket_manager

router = APIRouter()


@router.websocket("/messages/{message_id}")
async def message_steps_websocket(websocket: WebSocket, message_id: int) -> None:
    await websocket_manager.connect(message_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        websocket_manager.disconnect(message_id, websocket)
