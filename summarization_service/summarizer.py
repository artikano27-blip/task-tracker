import httpx

from config import settings
from prompts import SYSTEM_PROMPT
from schemas import DailyTaskReport
import logging

logger = logging.getLogger(__name__)


def _format_tasks_for_prompt(username: str, tasks: DailyTaskReport) -> str:
    sections = [f"Имя пользователя: {username}"]

    if tasks.completed:
        completed_list = "\n".join(f"- {item}" for item in tasks.completed)
        sections.append(f"Выполненные задачи:\n{completed_list}")

    if tasks.created:
        created_list = "\n".join(f"- {item}" for item in tasks.created)
        sections.append(f"Новые созданные задачи:\n{created_list}")

    if tasks.updated:
        updated_list = "\n".join(f"- {item}" for item in tasks.updated)
        sections.append(f"Обновлённые задачи:\n{updated_list}")

    if tasks.pending:
        pending_list = "\n".join(f"- {item}" for item in tasks.pending)
        sections.append(
            f"Невыполненные задачи (всего {tasks.pending_count}, показаны самые старые):\n{pending_list}"
        )

    return "\n\n".join(sections)


def _stats_line(tasks: DailyTaskReport) -> str:
    return (f"За сутки выполнено задач: {len(tasks.completed)}. "
            f"Осталось невыполненных: {tasks.pending_count}.")


def _fallback_text(tasks: DailyTaskReport) -> str:
    parts = []
    for title, items in (("Выполнено", tasks.completed),
                         ("Добавлено", tasks.created),
                         ("Изменено", tasks.updated),
                         ("Не выполнено", tasks.pending)):
        if items:
            parts.append(f"{title}:\n" + "\n".join(f"• {i}" for i in items))
    return "\n\n".join(parts)


async def generate_summary(client, username, tasks) -> str:
    stats = _stats_line(tasks)
    if not (tasks.completed or tasks.created or tasks.updated):
        return (f"{stats}\n\nЗа последние 24 часа изменений по задачам не было. "
                "Отличный повод запланировать пару шагов на завтра!")

    user_content = _format_tasks_for_prompt(username, tasks)
    try:
        response = await client.post(
            settings.GROQ_API_URL,
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}",
                     "Content-Type": "application/json"},
            json={"model": settings.GROQ_MODEL,
                  "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                               {"role": "user", "content": user_content}],
                  "temperature": 0.6},
            timeout=20.0,
        )
        response.raise_for_status()
        body = (response.json()["choices"][0]["message"]["content"] or "").strip()
        if not body:
            raise ValueError("пустой ответ модели")
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        logger.warning("LLM недоступна, отправляем шаблонный отчёт: %s", exc)
        body = _fallback_text(tasks)

    return f"{stats}\n\n{body}"
