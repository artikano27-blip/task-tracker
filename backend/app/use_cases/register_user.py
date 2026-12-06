import asyncio
import logging
import uuid
from typing import Sequence

from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.db_errors import violated_constraint
from app.core.exceptions import UserAlreadyExistsError, UserEmailAlreadyExistsError, TaskQueueError
from app.core.security import hash_password
from app.core.unit_of_work import SqlAlchemyUnitOfWork
from app.models import User, Column
from app.repositories.session_repository import SessionRepository
from app.schemas import UserCreate
from app.schemas.token import AuthResult
from app.services.task_queue_service import TaskQueueService
from app.use_cases.auth_helpers import build_auth_result
from app.models.user import User, USERNAME_UNIQUE, EMAIL_UNIQUE

logger = logging.getLogger(__name__)


class RegisterCase:
    def __init__(self, unit: SqlAlchemyUnitOfWork, session_repo: SessionRepository,
                 task_queue: TaskQueueService):
        self.unit = unit
        self.session_repo = session_repo
        self.task_queue = task_queue

    async def _create_default_columns(self, user_id: uuid.UUID) -> Sequence[Column]:
        columns = [
            Column(title=title, position=idx, user_id=user_id)
            for idx, title in enumerate(settings.DEFAULT_COLUMNS)
        ]
        return await self.unit.columns.create_many(columns)

    async def execute(self, user_in: UserCreate) -> AuthResult:
        hashed_password = await asyncio.to_thread(hash_password, user_in.password)

        new_user = User(
            username=user_in.username,
            email=user_in.email,
            hashed_password=hashed_password,
        )
        try:
            async with self.unit:
                created_user = await self.unit.users.create(new_user)
                await self._create_default_columns(created_user.id)
        except IntegrityError as exc:
            constraint = violated_constraint(exc)
            if constraint == USERNAME_UNIQUE:
                raise UserAlreadyExistsError from None
            if constraint == EMAIL_UNIQUE:
                raise UserEmailAlreadyExistsError from None
            raise

        try:
            await self.task_queue.queue_registration_email(new_user.email, new_user.username)
        except TaskQueueError:
            logger.exception("Регистрационное письмо не поставлено в очередь")

        auth_result = await build_auth_result(created_user, self.session_repo)
        return auth_result
