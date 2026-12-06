import asyncio
import uuid
from typing import Any

from kombu.exceptions import OperationalError as BrokerUnavailableError

from app.core.exceptions import TaskQueueError


class TaskQueueService:
    async def queue_registration_email(self, recipient_email: str, username: str) -> None:
        from app.tasks.email import send_registration_email
        await self._enqueue(send_registration_email,
                            recipient_email=recipient_email, username=username)

    async def queue_daily_summary(self, user_id: uuid.UUID) -> None:
        from app.tasks.email import process_user_daily_summary
        await self._enqueue(process_user_daily_summary, user_id=str(user_id))

    async def queue_summary_email(self, email: str, username: str, summary_text: str) -> None:
        from app.tasks.email import send_summary_email
        await self._enqueue(send_summary_email,
                            email=email, username=username, summary_text=summary_text)

    @staticmethod
    async def _enqueue(task: Any, **kwargs) -> None:
        try:
            await asyncio.to_thread(task.delay, **kwargs)
        except BrokerUnavailableError as exc:
            raise TaskQueueError(task=task.name) from exc