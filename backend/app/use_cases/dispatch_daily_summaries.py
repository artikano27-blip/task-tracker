import logging

from app.core.exceptions import TaskQueueError
from app.core.unit_of_work import SqlAlchemyUnitOfWork
from app.services.task_queue_service import TaskQueueService

logger = logging.getLogger(__name__)


class DispatchDailySummariesCase:
    def __init__(self, unit: SqlAlchemyUnitOfWork, queue: TaskQueueService):
        self.unit = unit
        self.queue = queue

    async def execute(self) -> None:
        async with self.unit:
            user_ids = await self.unit.users.get_all()
        if not user_ids:
            return

        failed = 0
        for user_id in user_ids:
            try:
                await self.queue.queue_daily_summary(user_id)
            except TaskQueueError:
                failed += 1
                logger.exception("Не поставлена сводка для пользователя %s", user_id)

        if failed:
            logger.error("Не поставлено сводок: %d из %d", failed, len(user_ids))