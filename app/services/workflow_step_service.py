from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import ModelNotFoundError
from app.models.workflow_step import WorkflowStep
from app.schemas.workflow_step import WorkflowStepListItemResponse
from app.repositories.message_repository import message_repository
from app.repositories.message_workflow_step_repository import message_workflow_step_repository
from app.repositories.workflow_step_repository import workflow_step_repository
from app.core.translator import trans


class WorkflowStepService:
    async def get_by_name(self, db: AsyncSession, name: str) -> Optional[WorkflowStep]:
        return await workflow_step_repository.get_by_name(db, name=name)

    async def get_first_step(self, db: AsyncSession) -> Optional[WorkflowStep]:
        return await workflow_step_repository.get_first_step(db)

    async def get_next_step(self, db: AsyncSession, current_order: int) -> Optional[WorkflowStep]:
        return await workflow_step_repository.get_next_step(db, current_order=current_order)

    async def get_all_ordered(self, db: AsyncSession) -> list[WorkflowStep]:
        return await workflow_step_repository.get_all_ordered(db)

    async def get_steps(
        self,
        db: AsyncSession,
        locale: str = "es",
        message_id: Optional[int] = None,
    ) -> list[WorkflowStepListItemResponse]:
        status_by_step_id: dict[int, str] = {}
        if message_id is not None:
            message = await message_repository.get(db, id=message_id)
            if not message:
                raise ModelNotFoundError("Message not found")

            message_steps = await message_workflow_step_repository.get_by_message_id(
                db,
                message_id=message_id,
            )
            status_by_step_id = {
                mws.workflow_step_id: mws.status
                for mws in message_steps
            }

        steps = await workflow_step_repository.get_all_ordered(db)
        return [
            WorkflowStepListItemResponse(
                id=step.id,
                order=step.order,
                name=step.name,
                label=trans(f"workflow_steps.{step.name}", locale=locale),
                status=status_by_step_id.get(step.id, "pending"),
            )
            for step in steps
        ]


workflow_step_service = WorkflowStepService()

