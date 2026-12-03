import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


class StepNotifierService:
    async def notify_running(self, message_workflow_step_id: int) -> None:
        url = f"{settings.API_INTERNAL_URL.rstrip('/')}/notify/{message_workflow_step_id}/running"
        headers: dict[str, str] = {}
        if settings.API_INTERNAL_HOST:
            headers["Host"] = settings.API_INTERNAL_HOST

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(url, headers=headers)
                response.raise_for_status()
            logger.info(
                f"Notified running status for message_workflow_step_id={message_workflow_step_id}"
            )
        except Exception as exc:
            logger.error(
                f"Failed to notify running status for message_workflow_step_id={message_workflow_step_id}: {exc}"
            )


step_notifier_service = StepNotifierService()
