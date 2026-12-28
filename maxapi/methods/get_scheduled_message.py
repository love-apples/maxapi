"""Получить одно отложенное сообщение по ID."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast
from urllib.parse import quote

from ..connection.base import BaseConnection
from ..enums.api_path import ApiPath
from ..enums.http_method import HTTPMethod
from ..types.scheduled_message import ScheduledMessage

if TYPE_CHECKING:
    from ..bot import Bot


class GetScheduledMessage(BaseConnection):
    """Получить одно отложенное сообщение по ID."""

    def __init__(self, bot: Bot, message_id: str):
        super().__init__()
        if not message_id:
            raise ValueError("message_id не должен быть пустым")
        self.bot = bot
        self.message_id = message_id

    async def fetch(self) -> ScheduledMessage:
        """Выполнить запрос к MAX."""
        response = await self.request(
            method=HTTPMethod.GET,
            path=ApiPath.SCHEDULED_MESSAGES
            + "/"
            + quote(self.message_id, safe=""),
            params=self._ensure_bot().params,
            model=ScheduledMessage,
        )
        return cast(ScheduledMessage, response)
