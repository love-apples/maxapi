"""Редактирование отложенного сообщения."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..enums.http_method import HTTPMethod
from ..types.scheduled_message import ScheduledMessage
from ._scheduled import ScheduledWrite

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    from ..bot import Bot
    from ..enums.parse_mode import TextFormat
    from ..types.attachments import AttachmentInput
    from ..types.message import NewMessageLink


class EditScheduledMessage(ScheduledWrite):
    """Изменить сообщение до его отправки."""

    def __init__(
        self,
        bot: Bot,
        message_id: str,
        *,
        scheduled_at: datetime | int,
        text: str | None = None,
        attachments: Sequence[AttachmentInput] | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        notify: bool | None = None,
    ):
        if not message_id:
            raise ValueError("message_id не должен быть пустым")
        super().__init__(
            bot,
            scheduled_at=scheduled_at,
            text=text,
            attachments=attachments,
            link=link,
            format=format,
            notify=notify,
        )
        self.message_id = message_id

    async def fetch(self) -> ScheduledMessage:
        """Вернуть изменённое сообщение с актуальным mid."""
        return await self._write(
            HTTPMethod.PUT,
            ScheduledMessage,
            params={
                **self._ensure_bot().params,
                "message_id": self.message_id,
            },
        )
