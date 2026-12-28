"""Удалить сообщение до его отправки."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ..connection.base import BaseConnection
from ..enums.api_path import ApiPath
from ..enums.http_method import HTTPMethod
from .types.scheduled_message import DeleteScheduledMessageResult

if TYPE_CHECKING:
    from ..bot import Bot


class DeleteScheduledMessage(BaseConnection):
    """Удалить сообщение до его отправки."""

    def __init__(self, bot: Bot, message_id: str):
        super().__init__()
        if not message_id:
            raise ValueError("message_id не должен быть пустым")
        self.bot = bot
        self.message_id = message_id

    async def fetch(self) -> DeleteScheduledMessageResult:
        """Выполнить запрос к MAX."""
        response = await self.request(
            method=HTTPMethod.DELETE,
            path=ApiPath.SCHEDULED_MESSAGES,
            params={
                **self._ensure_bot().params,
                "message_id": self.message_id,
            },
            model=DeleteScheduledMessageResult,
        )
        return cast(DeleteScheduledMessageResult, response)
