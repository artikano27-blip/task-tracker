from sqlalchemy.exc import IntegrityError


def violated_constraint(exc: IntegrityError) -> str | None:
    original = getattr(exc.orig, "__cause__", None)  # исходная ошибка asyncpg
    return getattr(original, "constraint_name", None)