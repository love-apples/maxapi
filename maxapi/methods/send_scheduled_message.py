"""Создание отложенного сообщения."""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from ..enums.http_method import HTTPMethod
from ..utils.params import bool_to_query
from ._scheduled import ScheduledWrite
from .types.scheduled_message import SendScheduledMessageResult

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    from ..bot import Bot
    from ..enums.parse_mode import TextFormat
    from ..types.attachments import AttachmentInput
    from ..types.message import NewMessageLink


class SendScheduledMessage(ScheduledWrite):
    """Запланировать сообщение одному пользователю или в один чат."""

    def __init__(
        self,
        bot: Bot,
        *,
        scheduled_at: datetime | int,
        chat_id: int | None = None,
        user_id: int | None = None,
        text: str | None = None,
        attachments: Sequence[AttachmentInput] | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        notify: bool | None = None,
        disable_link_preview: bool | None = None,
        idempotency_key: UUID | str | None = None,
    ):
        if (chat_id is None) == (user_id is None):
            raise ValueError("Укажите либо chat_id, либо user_id")
        if not (text or attachments or link):
            raise ValueError("Передайте text, attachments или link")
        super().__init__(
            bot,
            scheduled_at=scheduled_at,
            text=text,
            attachments=attachments,
            link=link,
            format=format,
            notify=notify,
        )
        key = (
            uuid4() if idempotency_key is None else UUID(str(idempotency_key))
        )
        if key.version != 4:
            raise ValueError("idempotency_key должен быть UUID v4")
        self.idempotency_key = str(key)
        self.chat_id = chat_id
        self.user_id = user_id
        self.disable_link_preview = disable_link_preview

    async def fetch(self) -> SendScheduledMessageResult:
        """Создать сообщение с постоянным ключом для повторов."""
        params = self._ensure_bot().params.copy()
        if self.chat_id is not None:
            params["chat_id"] = self.chat_id
        else:
            params["user_id"] = self.user_id
        if self.disable_link_preview is not None:
            params["disable_link_preview"] = bool_to_query(
                self.disable_link_preview
            )
        return await self._write(
            HTTPMethod.POST,
            SendScheduledMessageResult,
            params=params,
            headers={"Idempotency-key": self.idempotency_key},
        )
