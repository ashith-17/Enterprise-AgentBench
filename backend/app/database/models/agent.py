from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.database.base import Base


class Agent(Base):
    """
    AI Agent belonging to a project.
    """

    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    agent_type: Mapped[str] = mapped_column(
        String(100),
        default="assistant",
        nullable=False,
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        default="gpt-4o-mini",
        nullable=False,
    )

    system_prompt: Mapped[str] = mapped_column(
        String(5000),
        default="You are a helpful assistant.",
        nullable=False,
    )

    temperature: Mapped[float] = mapped_column(
        default=0.7,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )