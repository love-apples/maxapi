"""Общая подготовка создания и редактирования отложенных сообщений."""

from __future__ import annotations

import asyncio
import time
from typing import TYPE_CHECKING, Any, TypeVar, cast

from ..connection.base import BaseConnection
from ..enums.api_path import ApiPath
from ..enums.parse_mode import TextFormat
from ..exceptions.max import MaxApiError
from ..types.attachments import Attachment, AttachmentButton, AttachmentUpload
from ..types.input_media import InputMedia, InputMediaBuffer
from ..utils.message import process_input_media
from ..utils.time import to_ms

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    from ..bot import Bot
    from ..enums.http_method import HTTPMethod
    from ..types.attachments import AttachmentInput
    from ..types.message import NewMessageLink

_Result = TypeVar("_Result")


class ScheduledWrite(BaseConnection):
    """Тело запроса NewScheduledMessageBody и ожидание готовности медиа."""

    def __init__(
        self,
        bot: Bot,
        *,
        scheduled_at: datetime | int,
        text: str | None = None,
        attachments: Sequence[AttachmentInput] | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        notify: bool | None = None,
    ):
        super().__init__()
        self.bot = bot
        if text is not None and len(text) > 4000:
            raise ValueError("text должен быть не длиннее 4000 символов")
        if attachments is not None and len(attachments) > 12:
            raise ValueError("Допустимо не более 12 вложений")
        self.scheduled_at = to_ms(scheduled_at)
        self.text = text
        self.attachments = attachments
        self.link = link
        self.format = TextFormat(format) if format is not None else None
        self.notify = notify

    async def _body(self) -> dict[str, Any]:
        data: dict[str, Any] = {"scheduled_at": self.scheduled_at}
        if self.text is not None:
            data["text"] = self.text
        if self.link is not None:
            data["link"] = self.link.model_dump()
        if self.notify is not None:
            data["notify"] = self.notify
        if self.format is not None:
            data["format"] = self.format.value
        if self.attachments is not None:
            data["attachments"] = await self._attachments(self.attachments)
        return data

    async def _attachments(
        self, items: Sequence[AttachmentInput]
    ) -> list[dict[str, Any]]:
        bot = self._ensure_bot()
        result = []
        uploaded = False
        for item in items:
            if isinstance(item, AttachmentButton) and not any(
                item.payload.buttons
            ):
                continue
            if isinstance(item, (InputMedia, InputMediaBuffer)):
                media = await process_input_media(self, bot, item)
                result.append(media.model_dump())
                uploaded = True
            elif isinstance(item, Attachment) and isinstance(
                item.payload, AttachmentUpload
            ):
                result.append(item.payload.model_dump())
            else:
                result.append(item.model_dump())
        if uploaded:
            await asyncio.sleep(bot.after_input_media_delay)
        return result

    async def _write(
        self, method: HTTPMethod, model: type[_Result], **kwargs: Any
    ) -> _Result:
        bot = self._ensure_bot()
        body = await self._body()
        started = time.monotonic()
        delay = bot.after_upload_retry_delay
        timeout = bot.after_upload_give_up_timeout
        # Повторно используем те же токены вложений и ключ запроса.
        attempt = 0
        while True:
            attempt += 1
            try:
                response = await self.request(
                    method=method,
                    path=ApiPath.SCHEDULED_MESSAGES,
                    model=model,
                    json=body,
                    **kwargs,
                )
                return cast(_Result, response)
            except MaxApiError as exc:
                if (
                    not isinstance(exc.raw, dict)
                    or exc.raw.get("code") != "attachment.not.ready"
                    or attempt >= bot.after_upload_attempts
                    or (
                        timeout is not None
                        and time.monotonic() - started + delay > timeout
                    )
                ):
                    raise
                await asyncio.sleep(delay)
