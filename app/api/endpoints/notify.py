from typing import Any
from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_db
from app.core.exceptions import ModelNotFoundError
from app.core.websocket_manager import websocket_manager
from app.repositories.message_workflow_step_repository import message_workflow_step_repository

router = APIRouter()


@router.post("/{message_workflow_step_id}/running")
async def notify_step_running(
    message_workflow_step_id: int = Path(
        ...,
        description="The ID of the message workflow step that started running",
    ),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    mws = await message_workflow_step_repository.get(db, id=message_workflow_step_id)
    if not mws:
        raise ModelNotFoundError("MessageWorkflowStep not found")

    payload: dict[str, Any] = {
        "message_workflow_step_id": mws.id,
        "message_id": mws.message_id,
        "workflow_step_id": mws.workflow_step_id,
        "status": "running",
        "started_at": mws.started_at.isoformat() if mws.started_at else None,
    }
    notified_clients = await websocket_manager.send_to_message(mws.message_id, payload)
    return {
        "notified": True,
        "clients": notified_clients,
        "payload": payload,
    }
