from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    ForeignKey,
    String,
    Uuid,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.agent import AgentWork
    from app.models.message import Message


class Conversation(TimestampMixin, Base):

    __tablename__ = "conversations"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    agent_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            "agents.id",
            ondelete="CASCADE",
        ),
        index=True,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(100),
        default="新对话",
        server_default="新对话",
        nullable=False,
    )

    agent: Mapped[AgentWork] = relationship(
        back_populates="conversations",
        lazy="raise",
    )

    messages: Mapped[list[Message]] = relationship(
        back_populates="conversation",
        cascade="save-update, merge, delete, delete-orphan",
        passive_deletes=True,
        lazy="raise",
        order_by="Message.id",
    )