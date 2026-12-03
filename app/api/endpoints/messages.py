from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.message import MessageCreate, MessageResponse
from app.schemas.workflow_step import WorkflowStepListItemResponse
from app.api.dependencies import get_db
from app.services.message_service import message_service
from app.services.workflow_step_service import workflow_step_service

router = APIRouter()

@router.post("/orders/{order_id}/messages", response_model=MessageResponse, status_code=201)
async def create_message(
    message_in: MessageCreate,
    order_id: int = Path(..., description="The ID of the order to add the message to"),
    db: AsyncSession = Depends(get_db)
):
    return await message_service.create_message_for_order(db, order_id=order_id, message_in=message_in)


@router.get("/messages/{message_id}/steps", response_model=list[WorkflowStepListItemResponse])
async def get_message_steps(
    message_id: int = Path(..., description="The ID of the message"),
    db: AsyncSession = Depends(get_db),
) -> list[WorkflowStepListItemResponse]:
    return await workflow_step_service.get_steps(db, locale="es", message_id=message_id)
