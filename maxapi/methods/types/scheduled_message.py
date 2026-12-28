"""Результаты создания и удаления отложенных сообщений."""

from pydantic import BaseModel

from ...types.scheduled_message import ScheduledMessage


class SendScheduledMessageResult(BaseModel):
    """Ответ MAX на создание отложенного сообщения."""

    message: ScheduledMessage


class DeleteScheduledMessageResult(BaseModel):
    """Результат удаления отложенного сообщения."""

    success: bool
    code: str | None = None
    message: str | None = None
