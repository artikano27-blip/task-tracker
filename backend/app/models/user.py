from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models import Task, Column

import uuid
from datetime import datetime

from sqlalchemy import String, UUID, DateTime, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

USERNAME_UNIQUE = "uq_users_username"
EMAIL_UNIQUE = "ix_users_email"

class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("username", name=USERNAME_UNIQUE),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    username: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now())

    tasks: Mapped[list["Task"]] = relationship(back_populates="author")
    columns: Mapped[list["Column"]] = relationship(back_populates="user")