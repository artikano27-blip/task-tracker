import logging
import asyncio
import json
from aiokafka import AIOKafkaConsumer
from pydantic import ValidationError
from app.core.config import settings
from app.core.exceptions import TaskQueueError
from app.core.providers import get_task_queue_service
from app.schemas.summary import SummaryResponse

logger = logging.getLogger(__name__)


async def run_consumer():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_SUMMARY_RESPONSE_TOPIC,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id=settings.KAFKA_BACKEND_GROUP_ID,
        enable_auto_commit=False,
    )
    queue = get_task_queue_service()
    await consumer.start()
    logger.info("🎧 Слушатель summary_consumer запущен...")
    try:
        async for msg in consumer:
            try:
                data = json.loads(msg.value)
                response = SummaryResponse.model_validate(data)

            except (ValueError, TypeError):
                logger.error("Ошибка десериализации данных, ответ исключён")
                await consumer.commit()
                continue
            try:
                await queue.queue_summary_email(
                    email=response.email,
                    username=response.username,
                    summary_text=response.summary_text,
                )
                await consumer.commit()
                logger.info("✅ Ответ обработан и отправлен в очередь")
            except TaskQueueError:
                logger.exception("Очередь недоступна, сообщение будет прочитано повторно")
                raise
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(run_consumer())
