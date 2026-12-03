import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class StepNotifierService:
    async def notify_running(self, message_workflow_step_id: int) -> None:
        await self._notify(message_workflow_step_id, "running")

    async def notify_completed(self, message_workflow_step_id: int) -> None:
        await self._notify(message_workflow_step_id, "completed")

    async def notify_failed(self, message_workflow_step_id: int) -> None:
        await self._notify(message_workflow_step_id, "failed")

    async def _notify(self, message_workflow_step_id: int, status: str) -> None:
        url = f"{settings.API_INTERNAL_URL.rstrip('/')}/notify/{message_workflow_step_id}/{status}"
        headers: dict[str, str] = {}
        if settings.API_INTERNAL_HOST:
            headers["Host"] = settings.API_INTERNAL_HOST

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(url, headers=headers)
                response.raise_for_status()
            logger.info(
                f"Notified {status} status for message_workflow_step_id={message_workflow_step_id}"
            )
        except Exception as exc:
            logger.error(
                f"Failed to notify {status} status for message_workflow_step_id={message_workflow_step_id}: {exc}"
            )


step_notifier_service = StepNotifierService()
