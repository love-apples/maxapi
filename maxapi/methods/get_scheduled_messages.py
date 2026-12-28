"""Список отложенных сообщений."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ..connection.base import BaseConnection
from ..enums.api_path import ApiPath
from ..enums.http_method import HTTPMethod
from ..types.scheduled_message import ScheduledMessages
from ..utils.time import to_ms

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    from ..bot import Bot


class GetScheduledMessages(BaseConnection):
    """Запросить сообщения чата или до 50 сообщений по ID."""

    def __init__(
        self,
        bot: Bot,
        *,
        chat_id: int | None = None,
        message_ids: Sequence[str] | None = None,
        before: datetime | int | None = None,
        after: datetime | int | None = None,
        count: int | None = None,
    ):
        super().__init__()
        self.bot = bot
        if (chat_id is None) == (message_ids is None):
            raise ValueError("Укажите либо chat_id, либо message_ids")
        if count is not None and not 1 <= count <= 100:
            raise ValueError("count должен быть в диапазоне от 1 до 100")
        self.params = bot.params.copy()
        if message_ids is not None:
            if (
                isinstance(message_ids, str)
                or not 1 <= len(message_ids) <= 50
                or not all(message_ids)
            ):
                raise ValueError("message_ids должен содержать от 1 до 50 ID")
            self.params["message_ids"] = ",".join(message_ids)
        else:
            self.params["chat_id"] = chat_id
            if count is not None:
                self.params["count"] = count
        if before is not None:
            self.params["before"] = to_ms(before)
        if after is not None:
            self.params["after"] = to_ms(after)

    async def fetch(self) -> ScheduledMessages:
        """Получить список до момента отправки."""
        response = await self.request(
            method=HTTPMethod.GET,
            path=ApiPath.SCHEDULED_MESSAGES,
            model=ScheduledMessages,
            params=self.params,
        )
        return cast(ScheduledMessages, response)
