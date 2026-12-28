"""Модели отложенных сообщений до момента отправки."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field

from .message import LinkedMessage, MessageBody, MessageStat, Recipient
from .users import User

if TYPE_CHECKING:
    from ..bot import Bot


class ScheduledMessage(BaseModel):
    """Отложенное сообщение или пост.

    Время хранится в миллисекундах Unix. При изменении времени
    отправки меняется и идентификатор в ``body.mid``. В событиях
    поле ``scheduled_at`` может отсутствовать.
    """

    recipient: Recipient
    timestamp: int
    scheduled_at: int | None = None
    sender: User | None = None
    link: LinkedMessage | None = None
    body: MessageBody | None = None
    stat: MessageStat | None = None
    url: str | None = None
    bot: Any | None = Field(default=None, exclude=True)

    if TYPE_CHECKING:
        bot: Bot | None  # type: ignore


class ScheduledMessages(BaseModel):
    """Список отложенных сообщений или постов."""

    messages: list[ScheduledMessage]
