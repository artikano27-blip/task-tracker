import uuid

from app.core.unit_of_work import SqlAlchemyUnitOfWork
from app.models import Task
from app.schemas.task import TaskMove
from app.use_cases.queries import get_task_for_user, get_column_for_user


class MoveTaskCase:
    def __init__(self, unit: SqlAlchemyUnitOfWork):
        self.unit = unit

    async def execute(self, task_id: uuid.UUID, user_id: uuid.UUID, task_in: TaskMove) -> Task:
        async with self.unit:
            task = await get_task_for_user(self.unit.tasks, task_id, user_id)
            target_id = task_in.target_column_id
            cross_column = task.column_id != target_id
            if cross_column:
                await get_column_for_user(self.unit.columns, target_id, user_id)

            max_pos = await self.unit.tasks.get_max_position(target_id)
            last_index = (max_pos if max_pos is not None else -1) + (1 if cross_column else 0)
            new_position = min(task_in.new_position, last_index)

            if not cross_column and task.position == new_position:
                return task

            if cross_column:
                await self.unit.tasks.shift_from_position(target_id, new_position, 1)
                await self.unit.tasks.shift_from_position(task.column_id, task.position + 1, -1)
            elif task.position < new_position:
                await self.unit.tasks.shift_range(
                    column_id=target_id, start_pos=task.position + 1, end_pos=new_position, step=-1)
            else:
                await self.unit.tasks.shift_range(
                    column_id=target_id, start_pos=new_position, end_pos=task.position - 1, step=1)

            return await self.unit.tasks.move(task, target_id, new_position)