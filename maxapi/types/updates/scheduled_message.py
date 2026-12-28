"""События отложенных сообщений и постов."""

from typing import Literal

from ...enums.update import UpdateType
from ..scheduled_message import ScheduledMessage
from .base_update import BaseUpdate


class _WithMessage(BaseUpdate):
    message: ScheduledMessage
    user_locale: str | None = None

    def get_ids(self) -> tuple[int | None, int | None]:
        """Вернуть идентификаторы чата и отправителя."""
        sender = self.message.sender
        return (
            self.message.recipient.chat_id,
            sender.user_id if sender else None,
        )


class ScheduledMessageCreated(_WithMessage):
    """Бот или пользователь создал отложенное сообщение."""

    update_type: Literal[UpdateType.SCHEDULED_MESSAGE_CREATED] = (
        UpdateType.SCHEDULED_MESSAGE_CREATED
    )


class ScheduledMessageEdited(_WithMessage):
    """Изменилось содержание или время отправки сообщения."""

    update_type: Literal[UpdateType.SCHEDULED_MESSAGE_EDITED] = (
        UpdateType.SCHEDULED_MESSAGE_EDITED
    )


class _WithMessageId(BaseUpdate):
    message_id: str
    chat_id: int
    user_id: int

    def get_ids(self) -> tuple[int, int]:
        """Вернуть идентификаторы чата и пользователя."""
        return self.chat_id, self.user_id


class ScheduledMessageRemoved(_WithMessageId):
    """Отложенное сообщение удалено до отправки."""

    update_type: Literal[UpdateType.SCHEDULED_MESSAGE_REMOVED] = (
        UpdateType.SCHEDULED_MESSAGE_REMOVED
    )


class ScheduledMessageFailed(_WithMessageId):
    """Сообщение не отправлено. Код 1 означает исчерпание попыток."""

    update_type: Literal[UpdateType.SCHEDULED_MESSAGE_FAILED] = (
        UpdateType.SCHEDULED_MESSAGE_FAILED
    )
    reason: int | None = None
