from __future__ import annotations

import os
import warnings
from typing import TYPE_CHECKING, Any

from aiohttp import ClientSession

from .client.default import DefaultConnectionProperties
from .client.ssl import with_default_connector
from .connection.base import BaseConnection
from .enums.sender_action import SenderAction
from .exceptions.max import InvalidToken
from .loggers import logger_bot
from .methods.add_admin_chat import AddAdminChat
from .methods.add_members_chat import AddMembersChat
from .methods.change_info import ChangeInfo
from .methods.delete_bot_from_chat import DeleteMeFromMessage
from .methods.delete_chat import DeleteChat
from .methods.delete_comment import DeleteComment
from .methods.delete_message import DeleteMessage
from .methods.delete_pin_message import DeletePinMessage
from .methods.delete_scheduled_message import DeleteScheduledMessage
from .methods.edit_chat import EditChat
from .methods.edit_comment import EditComment
from .methods.edit_message import EditMessage
from .methods.edit_scheduled_message import EditScheduledMessage
from .methods.get_chat_by_id import GetChatById
from .methods.get_chat_by_link import GetChatByLink
from .methods.get_chats import GetChats
from .methods.get_comment import GetComment
from .methods.get_comments import GetComments
from .methods.get_list_admin_chat import GetListAdminChat
from .methods.get_me import GetMe
from .methods.get_me_from_chat import GetMeFromChat
from .methods.get_members_chat import GetMembersChat
from .methods.get_message import GetMessage
from .methods.get_messages import GetMessages
from .methods.get_pinned_message import GetPinnedMessage
from .methods.get_scheduled_message import GetScheduledMessage
from .methods.get_scheduled_messages import GetScheduledMessages
from .methods.get_subscriptions import GetSubscriptions
from .methods.get_updates import GetUpdates
from .methods.get_upload_url import GetUploadURL
from .methods.get_video import GetVideo
from .methods.pin_message import PinMessage
from .methods.remove_admin import RemoveAdmin
from .methods.remove_member_chat import RemoveMemberChat
from .methods.send_action import SendAction
from .methods.send_callback import SendCallback
from .methods.send_comment import SendComment
from .methods.send_message import SendMessage
from .methods.send_scheduled_message import SendScheduledMessage
from .methods.set_commands import SetCommands
from .methods.subscribe_webhook import SubscribeWebhook
from .methods.unsubscribe_webhook import UnsubscribeWebhook
from .utils.message import process_input_media

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime
    from uuid import UUID

    from .dispatcher import Dispatcher
    from .enums.parse_mode import ParseMode, TextFormat
    from .enums.update import UpdateType
    from .enums.upload_type import UploadType
    from .filters.command import CommandsInfo
    from .methods.types.added_admin_chat import AddedListAdminChat
    from .methods.types.added_members_chat import AddedMembersChat
    from .methods.types.deleted_bot_from_chat import DeletedBotFromChat
    from .methods.types.deleted_chat import DeletedChat
    from .methods.types.deleted_comment import DeletedComment
    from .methods.types.deleted_message import DeletedMessage
    from .methods.types.deleted_pin_message import DeletedPinMessage
    from .methods.types.edited_comment import EditedComment
    from .methods.types.edited_message import EditedMessage
    from .methods.types.getted_list_admin_chat import GettedListAdminChat
    from .methods.types.getted_members_chat import GettedMembersChat
    from .methods.types.getted_pineed_message import GettedPin
    from .methods.types.getted_subscriptions import GettedSubscriptions
    from .methods.types.getted_upload_url import GettedUploadUrl
    from .methods.types.pinned_message import PinnedMessage
    from .methods.types.removed_admin import RemovedAdmin
    from .methods.types.removed_member_chat import RemovedMemberChat
    from .methods.types.scheduled_message import (
        DeleteScheduledMessageResult,
        SendScheduledMessageResult,
    )
    from .methods.types.sended_action import SendedAction
    from .methods.types.sended_callback import SendedCallback
    from .methods.types.sended_comment import SendedComment
    from .methods.types.sended_message import SendedMessage
    from .methods.types.setted_commands import SettedCommands
    from .methods.types.subscribed import Subscribed
    from .methods.types.unsubscribed import Unsubscribed
    from .types.attachments import AttachmentInput, Attachments
    from .types.attachments.attachment import Attachment
    from .types.attachments.image import PhotoAttachmentRequestPayload
    from .types.attachments.upload import AttachmentUpload
    from .types.attachments.video import Video
    from .types.chats import Chat, ChatMember, Chats
    from .types.command import BotCommand
    from .types.comment import CommentMessage, Comments
    from .types.input_media import InputMedia, InputMediaBuffer
    from .types.message import Message, Messages, NewMessageLink
    from .types.scheduled_message import ScheduledMessage, ScheduledMessages
    from .types.updates.message_callback import MessageForCallback
    from .types.users import ChatAdmin, User


class Bot(BaseConnection):
    """
    Основной класс для работы с API бота.

    Предоставляет методы для взаимодействия с чатами, сообщениями,
    пользователями и другими функциями бота.
    """

    def __init__(
        self,
        token: str | None = None,
        *,
        format: TextFormat | None = None,
        parse_mode: ParseMode | None = None,
        notify: bool | None = None,
        disable_link_preview: bool | None = None,
        auto_requests: bool = True,
        default_connection: DefaultConnectionProperties | None = None,
        after_input_media_delay: float | None = None,
        after_upload_attempts: int | None = None,
        after_upload_retry_delay: float | None = None,
        after_upload_give_up_timeout: float | None = None,
        auto_check_subscriptions: bool = True,
        marker_updates: int | None = None,
    ):
        """
        Инициализирует экземпляр бота.

        Args:
            token: Токен доступа к API бота. При None идет
                получение из под окружения MAX_BOT_TOKEN.
            format: Форматирование по
                умолчанию.
            parse_mode: Форматирование по
                умолчанию.
            notify: Отключение уведомлений при отправке
                сообщений.
            disable_link_preview: Если false, сервер не
                будет генерировать превью для ссылок в тексте сообщений.
            auto_requests: Автоматическое заполнение
                chat/from_user через API (по умолчанию True).
                При False дополнительные запросы для их заполнения не
                выполняются: в event.chat/event.from_user могут
                оставаться lazy ref с ручным await .fetch(), либо эти
                поля уже могут быть заполнены данными из payload
                события.
            default_connection:
                Настройки соединения.
            after_input_media_delay: Задержка после
                загрузки файла.
            after_upload_attempts: Количество попыток
                отправки сообщения после загрузки медиа
                (по умолчанию 5).
            after_upload_retry_delay: Задержка между
                попытками отправки после загрузки медиа в секундах
                (по умолчанию 2.0).
            after_upload_give_up_timeout: Максимальное
                общее время ожидания готовности медиа в секундах.
                None — без ограничения по времени, только по количеству
                попыток (по умолчанию None).
            auto_check_subscriptions: Проверка подписок для
                метода start_polling.
            marker_updates: Маркер для получения
                обновлений.
        """

        super().__init__()
        self.bot = self
        self.default_connection = (
            default_connection or DefaultConnectionProperties()
        )
        self.after_input_media_delay = after_input_media_delay or 2.0
        self.after_upload_attempts = (
            after_upload_attempts if after_upload_attempts is not None else 5
        )
        if self.after_upload_attempts < 1:
            raise ValueError("after_upload_attempts должно быть >= 1")
        self.after_upload_retry_delay = (
            after_upload_retry_delay
            if after_upload_retry_delay is not None
            else 2.0
        )
        if self.after_upload_retry_delay < 0:
            raise ValueError(
                "after_upload_retry_delay не может быть отрицательным"
            )
        self.after_upload_give_up_timeout = after_upload_give_up_timeout
        if (
            self.after_upload_give_up_timeout is not None
            and self.after_upload_give_up_timeout <= 0
        ):
            raise ValueError("after_upload_give_up_timeout должно быть > 0")
        self.auto_check_subscriptions = auto_check_subscriptions
        self.commands: list[CommandsInfo] = []

        self.__token = token or os.environ.get("MAX_BOT_TOKEN")
        if self.__token is None:
            raise InvalidToken(
                "Токен не может быть None. "
                'Укажите токен в Bot(token="...") '
                "или в переменную окружения MAX_BOT_TOKEN"
            )

        self.params: dict[str, Any] = {}
        self.headers: dict[str, Any] = {"Authorization": self.__token}
        self.marker_updates = marker_updates

        if parse_mode is not None:
            warnings.warn(
                "Параметр parse_mode устарел, используйте format.",
                DeprecationWarning,
                stacklevel=3,
            )
        self.parse_mode = parse_mode if parse_mode is not None else format
        self.notify = notify
        self.disable_link_preview = disable_link_preview
        self.auto_requests = auto_requests

        self.dispatcher: Dispatcher | None = None
        self._me: User | None = None

    def __repr__(self) -> str:
        return "Bot(token='***')"

    def set_marker_updates(self, marker_updates: int) -> None:
        """
        Устанавливает маркер для получения обновлений.

        Args:
            marker_updates: Маркер для получения обновлений.
        """

        self.marker_updates = marker_updates

    @property
    def handlers_commands(self) -> list[CommandsInfo]:
        """
        Возвращает список команд из зарегистрированных обработчиков
        текущего инстанса.

        Returns:
            List[CommandsInfo]: Список команд
        """

        return self.commands

    @property
    def me(self) -> User | None:
        """
        Возвращает объект пользователя (бота).

        Returns:
            User | None: Объект пользователя или None.
        """

        return self._me

    @me.setter
    def me(self, value: User | None) -> None:
        self._me = value

    def _resolve_disable_link_preview(
        self, *, disable_link_preview: bool | None
    ) -> bool | None:
        """
        Определяет флаг превью.

        Args:
            disable_link_preview: Локальный флаг.

        Returns:
            Optional[bool]: Итоговый флаг.
        """

        return (
            disable_link_preview
            if disable_link_preview is not None
            else self.disable_link_preview
        )

    def _resolve_notify(self, *, notify: bool | None) -> bool | None:
        """
        Определяет флаг уведомления.

        Args:
            notify: Локальный флаг.

        Returns:
            Optional[bool]: Итоговый флаг.
        """

        return notify if notify is not None else self.notify

    def resolve_format(
        self,
        format: TextFormat | None,
        parse_mode: ParseMode | None = None,
    ) -> TextFormat | None:
        """
        Определяет режим форматирования.

        Args:
            format: Локальный режим.
            parse_mode: Устаревший локальный режим.

        Returns:
            Optional[TextFormat]: Итоговый режим.
        """

        if parse_mode is not None:
            warnings.warn(
                "Параметр parse_mode устарел, используйте format.",
                DeprecationWarning,
                stacklevel=5,
            )

        return (
            format
            if format is not None
            else parse_mode
            if parse_mode is not None
            else self.parse_mode
        )

    def _resolve_parse_mode(self, mode: ParseMode | None) -> ParseMode | None:
        warnings.warn(
            "Метод _resolve_parse_mode устарел, используйте resolve_format.",
            DeprecationWarning,
            stacklevel=3,
        )
        return self.resolve_format(format=None, parse_mode=mode)

    async def close_session(self) -> None:
        """
        Закрывает текущую сессию aiohttp.

        Returns:
            None
        """

        if self.session is not None:
            await self.session.close()

    async def ensure_session(self) -> ClientSession:
        """
        Возвращает активную HTTP-сессию, создавая новую при необходимости.

        Returns:
            ClientSession: Активная aiohttp-сессия.
        """
        if not self.session or self.session.closed:
            self.session = ClientSession(
                timeout=self.default_connection.timeout,
                headers=self.headers,
                **with_default_connector(self.default_connection.kwargs),
            )
        return self.session

    async def send_message(
        self,
        chat_id: int | None = None,
        user_id: int | None = None,
        text: str | None = None,
        attachments: list[
            Attachment | InputMedia | InputMediaBuffer | AttachmentUpload
        ]
        | list[Attachments]
        | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        parse_mode: ParseMode | None = None,
        *,
        notify: bool | None = None,
        disable_link_preview: bool | None = None,
        sleep_after_input_media: bool | None = True,
    ) -> SendedMessage | None:
        """
        Отправляет сообщение в чат или пользователю.

        https://dev.max.ru/docs-api/methods/POST/messages

        Args:
            chat_id: ID чата для отправки (если не
                user_id).
            user_id: ID пользователя (если не chat_id).
            text: Текст сообщения.
            attachments: Вложения.
            link: Данные ссылки сообщения.
            notify: Флаг уведомления.
            format: Режим форматирования
                текста.
            parse_mode: Режим форматирования
                текста.
            disable_link_preview: Флаг генерации
                превью.
            sleep_after_input_media: Нужно ли делать
                задержку после загрузки вложений.

        Returns:
            Optional[SendedMessage]: Отправленное сообщение или ошибка.
        """

        return await SendMessage(
            bot=self,
            chat_id=chat_id,
            user_id=user_id,
            text=text,
            attachments=attachments,
            link=link,
            notify=self._resolve_notify(notify=notify),
            format=self.resolve_format(format, parse_mode),
            parse_mode=None,
            disable_link_preview=self._resolve_disable_link_preview(
                disable_link_preview=disable_link_preview,
            ),
            sleep_after_input_media=sleep_after_input_media,
        ).fetch()

    async def send_scheduled_message(
        self,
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
    ) -> SendScheduledMessageResult:
        """Создать отложенное сообщение или пост.

        Укажите chat_id или user_id и scheduled_at (datetime либо
        Unix-время в миллисекундах). Для повторного вызова передайте
        тот же idempotency_key (UUID v4). По умолчанию ключ новый.
        """
        return await SendScheduledMessage(
            bot=self,
            scheduled_at=scheduled_at,
            chat_id=chat_id,
            user_id=user_id,
            text=text,
            attachments=attachments,
            link=link,
            format=self.resolve_format(format),
            notify=self._resolve_notify(notify=notify),
            disable_link_preview=self._resolve_disable_link_preview(
                disable_link_preview=disable_link_preview
            ),
            idempotency_key=idempotency_key,
        ).fetch()

    async def edit_scheduled_message(
        self,
        message_id: str,
        *,
        scheduled_at: datetime | int,
        text: str | None = None,
        attachments: Sequence[AttachmentInput] | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        notify: bool | None = None,
    ) -> ScheduledMessage:
        """Изменить сообщение. При переносе времени меняется mid.

        Передайте scheduled_at в миллисекундах или как datetime.
        attachments=None сохраняет вложения, [] удаляет их.
        """
        return await EditScheduledMessage(
            bot=self,
            message_id=message_id,
            scheduled_at=scheduled_at,
            text=text,
            attachments=attachments,
            link=link,
            format=self.resolve_format(format),
            notify=self._resolve_notify(notify=notify),
        ).fetch()

    async def delete_scheduled_message(
        self, message_id: str
    ) -> DeleteScheduledMessageResult:
        """Удалить сообщение до его отправки."""
        return await DeleteScheduledMessage(
            bot=self, message_id=message_id
        ).fetch()

    async def get_scheduled_message(self, message_id: str) -> ScheduledMessage:
        """Получить одно отложенное сообщение по ID."""
        return await GetScheduledMessage(
            bot=self, message_id=message_id
        ).fetch()

    async def get_scheduled_messages(
        self,
        *,
        chat_id: int | None = None,
        message_ids: Sequence[str] | None = None,
        before: datetime | int | None = None,
        after: datetime | int | None = None,
        count: int | None = None,
    ) -> ScheduledMessages:
        """Получить сообщения одного чата или до 50 сообщений по ID."""
        return await GetScheduledMessages(
            bot=self,
            chat_id=chat_id,
            message_ids=message_ids,
            before=before,
            after=after,
            count=count,
        ).fetch()

    async def send_action(
        self,
        chat_id: int | None = None,
        action: SenderAction | str = SenderAction.TYPING_ON,
    ) -> SendedAction:
        """
        Отправляет действие в чат (например, "печатает").

        https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/actions

        Args:
            chat_id: ID чата.
            action: Тип действия.

        Returns:
            SendedAction: Результат отправки действия.
        """
        return await SendAction(
            bot=self, chat_id=chat_id, action=action
        ).fetch()

    async def edit_message(
        self,
        message_id: str,
        text: str | None = None,
        attachments: list[
            Attachment | InputMedia | InputMediaBuffer | AttachmentUpload
        ]
        | list[Attachments]
        | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        parse_mode: ParseMode | None = None,
        *,
        notify: bool | None = None,
        sleep_after_input_media: bool | None = True,
    ) -> EditedMessage | None:
        """
        Редактирует существующее сообщение.

        https://dev.max.ru/docs-api/methods/PUT/messages

        Args:
            message_id: ID сообщения.
            text: Новый текст.
            attachments: Новые вложения.
            link: Новая ссылка.
            notify: Флаг уведомления.
            format: Режим форматирования
                текста.
            parse_mode: Режим форматирования
                текста.
            sleep_after_input_media: Нужно ли делать
                задержку после загрузки вложений.

        Returns:
            Optional[EditedMessage]: Отредактированное сообщение
                или ошибка.
        """

        return await EditMessage(
            bot=self,
            message_id=message_id,
            text=text,
            attachments=attachments,
            link=link,
            notify=self._resolve_notify(notify=notify),
            format=self.resolve_format(format, parse_mode),
            parse_mode=None,
            sleep_after_input_media=sleep_after_input_media,
        ).fetch()

    async def delete_message(self, message_id: str) -> DeletedMessage:
        """
        Удаляет сообщение.

        https://dev.max.ru/docs-api/methods/DELETE/messages

        Args:
            message_id: ID сообщения.

        Returns:
            DeletedMessage: Результат удаления.
        """

        return await DeleteMessage(
            bot=self,
            message_id=message_id,
        ).fetch()

    async def delete_chat(self, chat_id: int) -> DeletedChat:
        """
        Удаляет чат.

        .. deprecated:: 1.1.0
            Метод удалён из официальной swagger-спецификации API MAX.
            Использование не рекомендуется.

        https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-

        Args:
            chat_id: ID чата.

        Returns:
            DeletedChat: Результат удаления чата.
        """

        warnings.warn(
            "bot.delete_chat() устарел и отсутствует в официальной "
            "swagger-спецификации API MAX. "
            "Использование не рекомендуется.",
            DeprecationWarning,
            stacklevel=2,
        )

        return await DeleteChat(
            bot=self,
            chat_id=chat_id,
        ).fetch()

    async def get_messages(
        self,
        chat_id: int | None = None,
        message_ids: list[str] | None = None,
        from_time: datetime | int | None = None,
        to_time: datetime | int | None = None,
        count: int | None = 50,
        *,
        before: datetime | int | None = None,
        after: datetime | int | None = None,
    ) -> Messages:
        """
        Получает сообщения из чата или по списку идентификаторов.

        Нужно передать ровно один из параметров: `chat_id`
        или `message_ids`.

        https://dev.max.ru/docs-api/methods/GET/messages

        Args:
            chat_id: ID чата, из которого нужно получить сообщения.
            message_ids: ID сообщений, которые нужно получить.
            from_time: Начало периода (миллисекунды). Устарело,
                используйте after.
            to_time: Конец периода (миллисекунды). Устарело,
                используйте before.
            count: Количество сообщений. Если None, параметр
                не отправляется.
            before: Конец периода (Unix timestamp в миллисекундах).
            after: Начало периода (Unix timestamp в миллисекундах).

        Returns:
            Messages: Список сообщений.
        """

        return await GetMessages(
            bot=self,
            chat_id=chat_id,
            message_ids=message_ids,
            from_time=from_time,
            to_time=to_time,
            count=count,
            before=before,
            after=after,
        ).fetch()

    async def get_message(self, message_id: str) -> Message:
        """
        Получает одно сообщение по ID.

        https://dev.max.ru/docs-api/methods/GET/messages/-messageId-

        Args:
            message_id: ID сообщения.

        Returns:
            Message: Объект сообщения.
        """

        return await GetMessage(bot=self, message_id=message_id).fetch()

    async def send_comment(
        self,
        message_id: str,
        text: str | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
        *,
        disable_link_preview: bool | None = None,
    ) -> SendedComment:
        """
        Отправляет комментарий к посту в канале.

        https://dev.max.ru/docs-api/methods/POST/messages/-messageId-/comments

        Args:
            message_id: ID поста (mid), к которому относится
                комментарий.
            text: Текст комментария.
            link: Ссылка на комментарий (например, ответ).
            format: Режим форматирования текста. В комментариях
                не поддерживаются упоминания и гиперссылки.
            disable_link_preview: Отключить превью ссылок
                (True — без превью).

        Returns:
            SendedComment: Отправленный комментарий.
        """

        return await SendComment(
            bot=self,
            message_id=message_id,
            text=text,
            link=link,
            format=self.resolve_format(format),
            disable_link_preview=self._resolve_disable_link_preview(
                disable_link_preview=disable_link_preview
            ),
        ).fetch()

    async def edit_comment(
        self,
        message_id: str,
        comment_id: str,
        text: str | None = None,
        link: NewMessageLink | None = None,
        format: TextFormat | None = None,
    ) -> EditedComment:
        """
        Редактирует комментарий к посту в канале.

        https://dev.max.ru/docs-api/methods/PUT/messages/-messageId-/comments

        Args:
            message_id: ID поста (mid), комментарий к которому
                нужно отредактировать.
            comment_id: ID редактируемого комментария.
            text: Новый текст комментария.
            link: Ссылка на комментарий (например, ответ).
            format: Режим форматирования текста. В комментариях
                не поддерживаются упоминания и гиперссылки.

        Returns:
            EditedComment: Результат редактирования.
        """

        return await EditComment(
            bot=self,
            message_id=message_id,
            comment_id=comment_id,
            text=text,
            link=link,
            format=self.resolve_format(format),
        ).fetch()

    async def delete_comment(
        self,
        message_id: str,
        comment_id: str,
    ) -> DeletedComment:
        """
        Удаляет комментарий к посту в канале.

        https://dev.max.ru/docs-api/methods/DELETE/messages/-messageId-/comments

        Args:
            message_id: ID поста (mid), комментарий к которому
                нужно удалить.
            comment_id: ID удаляемого комментария.

        Returns:
            DeletedComment: Результат удаления.
        """

        return await DeleteComment(
            bot=self,
            message_id=message_id,
            comment_id=comment_id,
        ).fetch()

    async def get_comments(
        self,
        message_id: str,
        comment_ids: list[str] | None = None,
        after: datetime | int | None = None,
        before: datetime | int | None = None,
        count: int | None = 50,
    ) -> Comments:
        """
        Получает комментарии к посту в канале.

        https://dev.max.ru/docs-api/methods/GET/messages/-messageId-/comments

        Args:
            message_id: ID поста (mid), к которому относятся
                комментарии.
            comment_ids: ID комментариев, которые нужно получить.
                Если указан, пагинация игнорируется.
            after: Начало периода (Unix timestamp в миллисекундах).
            before: Конец периода (Unix timestamp в миллисекундах).
            count: Количество комментариев. Если None, параметр
                не отправляется.

        Returns:
            Comments: Список комментариев.
        """

        return await GetComments(
            bot=self,
            message_id=message_id,
            comment_ids=comment_ids,
            after=after,
            before=before,
            count=count,
        ).fetch()

    async def get_comment(
        self,
        message_id: str,
        comment_id: str,
    ) -> CommentMessage:
        """
        Получает один комментарий к посту по ID.

        https://dev.max.ru/docs-api/methods/GET/messages/-messageId-/comments/-commentId-

        Args:
            message_id: ID поста (mid).
            comment_id: ID комментария.

        Returns:
            CommentMessage: Объект комментария.
        """

        return await GetComment(
            bot=self,
            message_id=message_id,
            comment_id=comment_id,
        ).fetch()

    async def get_me(self) -> User:
        """
        Получает информацию о текущем боте.

        https://dev.max.ru/docs-api/methods/GET/me

        Returns:
            User: Объект пользователя бота.
        """

        return await GetMe(self).fetch()

    async def get_pin_message(self, chat_id: int) -> GettedPin:
        """
        Получает закрепленное сообщение в чате.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/pin

        Args:
            chat_id: ID чата.

        Returns:
            GettedPin: Закрепленное сообщение.
        """

        return await GetPinnedMessage(bot=self, chat_id=chat_id).fetch()

    async def change_info(
        self,
        first_name: str | None = None,
        last_name: str | None = None,
        description: str | None = None,
        commands: list[BotCommand] | None = None,
        photo: PhotoAttachmentRequestPayload | None = None,
    ) -> User:
        """
        Изменяет данные текущего бота (PATCH /me).

        .. deprecated:: 0.9.8
            Этот метод отсутствует в официальной swagger-спецификации API MAX.
            Использование не рекомендуется.

        https://dev.max.ru/docs-api/methods/PATCH/me

        Args:
            first_name: Новое имя бота (1–64 символа).
            last_name: Второе имя бота (1–64 символа).
            description: Новое описание бота
                (1–16000 символов).
            commands: Список команд бота
                (до 32 элементов). Передайте пустой список, чтобы
                удалить все команды.
            photo: Новое
                фото бота.

        Returns:
            User: Объект с обновлённой информацией о боте.
        """

        warnings.warn(
            "bot.change_info() устарел и отсутствует в официальной "
            "swagger-спецификации API MAX. "
            "Использование не рекомендуется.",
            DeprecationWarning,
            stacklevel=2,
        )

        return await ChangeInfo(
            bot=self,
            first_name=first_name,
            last_name=last_name,
            description=description,
            commands=commands,
            photo=photo,
        ).fetch()

    async def get_chats(
        self, count: int | None = None, marker: int | None = None
    ) -> Chats:
        """
        Получает список чатов бота.

        .. deprecated:: 1.1.0
            Начиная с июня 2026 года метод ``GET /chats`` больше не
            поддерживается. Готового списка чатов API не отдаёт ни
            через Long Polling, ни через Webhook — его нужно
            накапливать из событий.

        Рекомендованный сценарий замены — накапливать ``chat_id``
        самостоятельно:

        1. Получайте события ``bot_added``, ``bot_started``,
           ``bot_removed`` и ``bot_stopped`` — через Long Polling
           (хендлеры ``@dp.bot_added()`` и другие при
           ``dp.start_polling()``) или через Webhook
           (``bot.subscribe_webhook(url, update_types=[
           UpdateType.BOT_ADDED, UpdateType.BOT_STARTED,
           UpdateType.BOT_REMOVED, UpdateType.BOT_STOPPED])``).
        2. Извлекайте ``chat_id`` из входящих событий ``bot_added``
           и ``bot_started``.
        3. Храните ``chat_id`` самостоятельно: сохраняйте при
           получении события, учитывайте возможные дубли и удаляйте
           по ``bot_removed`` (для диалогов — по ``bot_stopped``).
        4. Используйте накопленные ``chat_id`` в остальных методах
           API, например ``bot.send_message()``.

        https://dev.max.ru/docs-api/methods/GET/chats

        Args:
            count: Количество запрашиваемых чатов от 1 до 100
                (по умолчанию 50).
            marker: Указатель на следующую страницу данных.
                Для первой страницы передайте None

        Returns:
            Chats: Список чатов.
        """

        warnings.warn(
            "bot.get_chats() устарел: начиная с июня 2026 года GET /chats не "
            "поддерживается — https://dev.max.ru/docs-api/methods/GET/chats. "
            "Ведите список чатов сами по событиям bot_added, bot_started, "
            "bot_removed и bot_stopped (Long Polling или "
            "bot.subscribe_webhook()).",
            DeprecationWarning,
            stacklevel=2,
        )

        return await GetChats(bot=self, count=count, marker=marker).fetch()

    async def get_chat_by_link(self, link: str) -> Chat:
        """
        Получает канал по публичной ссылке или алиасу.

        .. deprecated:: 1.2.1
            Метод удалён из текущей OpenAPI-спецификации API MAX.
            Использование не рекомендуется.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatLink-

        Args:
            link: Публичная ссылка или алиас канала.

        Returns:
            Chat: Объект чата.
        """

        warnings.warn(
            "bot.get_chat_by_link() устарел и отсутствует в текущей "
            "OpenAPI-спецификации API MAX. "
            "Использование не рекомендуется.",
            DeprecationWarning,
            stacklevel=2,
        )

        return await GetChatByLink(bot=self, link=link).fetch()

    async def get_chat_by_id(self, id: int) -> Chat:
        """
        Получает чат по ID.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-

        Args:
            id: ID чата.

        Returns:
            Chat: Объект чата.
        """

        return await GetChatById(bot=self, id=id).fetch()

    async def edit_chat(
        self,
        chat_id: int,
        icon: PhotoAttachmentRequestPayload | None = None,
        title: str | None = None,
        pin: str | None = None,
        description: str | None = None,
        *,
        notify: bool | None = None,
    ) -> Chat:
        """
        Редактирует информацию о чате.

        https://dev.max.ru/docs-api/methods/PATCH/chats/-chatId-

        Args:
            chat_id: ID чата.
            icon: Иконка.
            title: Новый заголовок (1-200 символов).
            pin: ID сообщения для закрепления.
            description: Новое описание чата или канала
                (0-16000 символов). Пустая строка удаляет описание.
            notify: Флаг уведомления.

        Returns:
            Chat: Обновленный объект чата.
        """

        return await EditChat(
            bot=self,
            chat_id=chat_id,
            icon=icon,
            title=title,
            pin=pin,
            description=description,
            notify=self._resolve_notify(notify=notify),
        ).fetch()

    async def get_video(self, video_token: str) -> Video:
        """
        Получает видео по токену.

        https://dev.max.ru/docs-api/methods/GET/videos/-videoToken-

        Args:
            video_token: Токен видео.

        Returns:
            Video: Объект видео.
        """

        return await GetVideo(bot=self, video_token=video_token).fetch()

    async def send_callback(
        self,
        callback_id: str,
        message: MessageForCallback | None = None,
        notification: str | None = None,
        *,
        disable_link_preview: bool | None = None,
    ) -> SendedCallback:
        """
        Отправляет callback ответ.

        https://dev.max.ru/docs-api/methods/POST/answers

        Args:
            callback_id: ID callback.
            message: Сообщение для отправки.
            notification: Текст уведомления.
            disable_link_preview: Отключить превью ссылок
                (True — без превью).

        Returns:
            SendedCallback: Результат отправки callback.
        """

        return await SendCallback(
            bot=self,
            callback_id=callback_id,
            message=message,
            notification=notification,
            disable_link_preview=self._resolve_disable_link_preview(
                disable_link_preview=disable_link_preview,
            ),
        ).fetch()

    async def pin_message(
        self, chat_id: int, message_id: str, *, notify: bool | None = None
    ) -> PinnedMessage:
        """
        Закрепляет сообщение в чате.

        https://dev.max.ru/docs-api/methods/PUT/chats/-chatId-/pin

        Args:
            chat_id: ID чата.
            message_id: ID сообщения.
            notify: Флаг уведомления.

        Returns:
            PinnedMessage: Закрепленное сообщение.
        """

        return await PinMessage(
            bot=self,
            chat_id=chat_id,
            message_id=message_id,
            notify=self._resolve_notify(notify=notify),
        ).fetch()

    async def delete_pin_message(
        self,
        chat_id: int,
    ) -> DeletedPinMessage:
        """
        Удаляет закрепленное сообщение в чате.

        https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/pin

        Args:
            chat_id: ID чата.

        Returns:
            DeletedPinMessage: Результат удаления.
        """

        return await DeletePinMessage(
            bot=self,
            chat_id=chat_id,
        ).fetch()

    async def get_me_from_chat(
        self,
        chat_id: int,
    ) -> ChatMember:
        """
        Получает информацию о боте в чате.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members/me

        Args:
            chat_id: ID чата.

        Returns:
            ChatMember: Информация о боте в чате.
        """

        return await GetMeFromChat(
            bot=self,
            chat_id=chat_id,
        ).fetch()

    async def delete_me_from_chat(
        self,
        chat_id: int,
    ) -> DeletedBotFromChat:
        """
        Удаляет бота из чата.

        https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members/me

        Args:
            chat_id: ID чата.

        Returns:
            DeletedBotFromChat: Результат удаления.
        """

        return await DeleteMeFromMessage(
            bot=self,
            chat_id=chat_id,
        ).fetch()

    async def get_list_admin_chat(
        self,
        chat_id: int,
        marker: int | None = None,
    ) -> GettedListAdminChat:
        """
        Получает список администраторов чата.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members/admins

        Args:
            chat_id: ID чата.
            marker: Указатель на следующую страницу данных.
                По умолчанию None.

        Returns:
            GettedListAdminChat: Список администраторов.
        """

        return await GetListAdminChat(
            bot=self,
            chat_id=chat_id,
            marker=marker,
        ).fetch()

    async def add_list_admin_chat(
        self,
        chat_id: int,
        admins: list[ChatAdmin],
        marker: int | None = None,
    ) -> AddedListAdminChat:
        """
        Назначает администраторов чата или канала.

        https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/members/admins

        Args:
            chat_id: ID чата.
            admins: Список администраторов.
            marker: Устаревший параметр, больше не отправляется в API.

        Returns:
            AddedListAdminChat: Результат добавления.
        """

        if marker is not None:
            warnings.warn(
                "Параметр marker в bot.add_list_admin_chat() устарел "
                "и игнорируется: POST /chats/{chatId}/members/admins "
                "больше не поддерживает marker.",
                DeprecationWarning,
                stacklevel=2,
            )

        return await AddAdminChat(
            bot=self,
            chat_id=chat_id,
            admins=admins,
        ).fetch()

    async def remove_admin(self, chat_id: int, user_id: int) -> RemovedAdmin:
        """
        Удаляет администратора из чата.

        https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members/admins/-userId-

        Args:
            chat_id: ID чата.
            user_id: ID пользователя.

        Returns:
            RemovedAdmin: Результат удаления.
        """

        return await RemoveAdmin(
            bot=self,
            chat_id=chat_id,
            user_id=user_id,
        ).fetch()

    async def get_chat_members(
        self,
        chat_id: int,
        user_ids: list[int] | None = None,
        marker: int | None = None,
        count: int | None = None,
    ) -> GettedMembersChat:
        """
        Получает участников чата.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members

        Args:
            chat_id: ID чата.
            user_ids: Список ID пользователей, чье членство нужно
                получить. Когда этот параметр передан, параметры count и
                marker игнорируются.
            marker: Указатель на следующую страницу данных.
                По умолчанию None.
            count: Количество участников, которых нужно вернуть.
                От 1 до 100 (по умолчанию 20).

        Returns:
            GettedMembersChat: Список участников.
        """

        return await GetMembersChat(
            bot=self,
            chat_id=chat_id,
            user_ids=user_ids,
            marker=marker,
            count=count,
        ).fetch()

    async def get_chat_member(
        self,
        chat_id: int,
        user_id: int,
    ) -> ChatMember | None:
        """
        Получает участника чата.

        https://dev.max.ru/docs-api/methods/GET/chats/-chatId-/members

        Args:
            chat_id: ID чата.
            user_id: ID участника.

        Returns:
            Optional[ChatMember]: Участник.
        """

        members = await self.get_chat_members(
            chat_id=chat_id, user_ids=[user_id]
        )

        if members.members:
            return members.members[0]

        return None

    async def add_chat_members(
        self,
        chat_id: int,
        user_ids: list[int],
    ) -> AddedMembersChat:
        """
        Добавляет участников в групповой чат.

        https://dev.max.ru/docs-api/methods/POST/chats/-chatId-/members

        Note:
            По changelog MAX API с 9 сентября 2026 работа метода
            ограничена, а в описании API указано, что могут
            потребоваться дополнительные права. Проверяйте поле
            success и failed_user_details в ответе.

        Args:
            chat_id: ID группового чата.
            user_ids: Список ID пользователей.

        Returns:
            AddedMembersChat: Результат добавления.
        """

        return await AddMembersChat(
            bot=self,
            chat_id=chat_id,
            user_ids=user_ids,
        ).fetch()

    async def kick_chat_member(
        self,
        chat_id: int,
        user_id: int,
        *,
        block: bool = False,
    ) -> RemovedMemberChat:
        """
        Исключает участника из чата.

        https://dev.max.ru/docs-api/methods/DELETE/chats/-chatId-/members

        Args:
            chat_id: ID чата.
            user_id: ID пользователя.
            block: Блокировать пользователя (по умолчанию False).

        Returns:
            RemovedMemberChat: Результат исключения.
        """

        return await RemoveMemberChat(
            bot=self,
            chat_id=chat_id,
            user_id=user_id,
            block=block,
        ).fetch()

    async def get_updates(
        self,
        limit: int | None = None,
        timeout: int | None = None,
        marker: int | None = None,
        types: Sequence[UpdateType] | None = None,
    ) -> dict:
        """
        Получает обновления для бота.

        https://dev.max.ru/docs-api/methods/GET/updates

        Returns:
            Dict: Список обновлений.
        """

        return await GetUpdates(
            bot=self, limit=limit, marker=marker, types=types, timeout=timeout
        ).fetch()

    async def get_upload_url(self, type: UploadType) -> GettedUploadUrl:
        """
        Получает URL для загрузки файлов.

        https://dev.max.ru/docs-api/methods/POST/uploads

        Лимиты сервера MAX по типам (форматы / лимиты):

        | Тип | Форматы | Максимум |
        | --- | --- | --- |
        | image | JPG/JPEG/PNG/GIF/TIFF/BMP/HEIC | 50 МБ, 7680×7680 px |
        | video | MP4, MOV, MKV, WEBM | 250 МБ |
        | audio | MP3, WAV, M4A и др. | 256 МБ, 60 мин |
        | file | TXT, DOC, PDF и др. | 4 ГБ |

        Для `image` и `audio` оба условия проверяются
        одновременно. Актуальные значения в коде —
        `maxapi.utils.upload_limits.UPLOAD_LIMITS`.

        Args:
            type: Тип загружаемого файла.

        Returns:
            GettedUploadUrl: URL для загрузки.
        """

        return await GetUploadURL(bot=self, type=type).fetch()

    async def upload_media(
        self, media: InputMedia | InputMediaBuffer
    ) -> AttachmentUpload:
        """
        Загружает медиа и возвращает вложение с токеном.

        Упрощает пользовательский сценарий получения token для
        `attachments` без ручного вызова низкоуровневых upload-методов.

        Сервер MAX ограничивает файлы по типу (см.
        `Bot.get_upload_url` и
        https://dev.max.ru/docs-api/methods/POST/uploads). Проверка
        размера выполняется в `upload_file`/`upload_file_buffer`
        при любой загрузке и лишь предупреждает в логе `bot` при
        превышении, исключение не выбрасывает — окончательную
        проверку (включая формат, разрешение изображения и
        длительность аудио) выполняет сервер MAX и может вернуть
        ошибку загрузки. `upload_file` читает файл целиком в
        память перед отправкой, поэтому для больших файлов (лимит
        сервера для `file` — 4 ГБ) практический потолок ограничен
        доступной ОЗУ.

        Args:
            media: Медиафайл для загрузки.

        Returns:
            AttachmentUpload: Вложение типа upload с payload.token.
        """

        return await process_input_media(
            base_connection=self,
            bot=self,
            att=media,
        )

    async def set_commands(self, *commands: BotCommand) -> SettedCommands:
        """
        Добавляет, изменяет или удаляет команды бота.

        https://dev.max.ru/docs-api/methods/PATCH/me/commands

        Вызов без аргументов удаляет все команды бота.

        Args:
            *commands: Команды, которые поддерживает бот
                (до 32 элементов).

        Returns:
            SettedCommands: Актуальный список команд бота.
        """

        return await SetCommands(bot=self, commands=list(commands)).fetch()

    async def set_my_commands(self, *commands: BotCommand) -> User:
        """
        Устанавливает список команд бота.

        .. deprecated:: 1.2.2
            Метод отправляет запрос на ``PATCH /me``, поддержка
            которого прекращается 15.09.2026. Используйте
            :meth:`set_commands`.

        Args:
            *commands: Список команд.

        Returns:
            User: Обновленная информация о боте.
        """

        warnings.warn(
            "bot.set_my_commands() отправляет PATCH /me, поддержка "
            "которого прекращается 15.09.2026. "
            "Используйте bot.set_commands().",
            DeprecationWarning,
            stacklevel=2,
        )

        return await ChangeInfo(bot=self, commands=list(commands)).fetch()

    async def get_subscriptions(self) -> GettedSubscriptions:
        """
        Получает список всех подписок.

        https://dev.max.ru/docs-api/methods/GET/subscriptions

        Returns:
            GettedSubscriptions: Объект со списком подписок.
        """

        return await GetSubscriptions(bot=self).fetch()

    async def subscribe_webhook(
        self,
        url: str,
        update_types: list[UpdateType] | None = None,
        secret: str | None = None,
    ) -> Subscribed:
        """
        Подписывает бота на получение обновлений через WebHook.

        https://dev.max.ru/docs-api/methods/POST/subscriptions

        Args:
            url: URL HTTP(S)-эндпойнта вашего бота.
            update_types: Список типов обновлений.
            secret: Секрет для Webhook (5-256 символов).

        Returns:
            Subscribed: Результат подписки.
        """

        return await SubscribeWebhook(
            bot=self, url=url, update_types=update_types, secret=secret
        ).fetch()

    async def unsubscribe_webhook(
        self,
        url: str,
    ) -> Unsubscribed:
        """
        Отписывает бота от получения обновлений через WebHook.

        https://dev.max.ru/docs-api/methods/DELETE/subscriptions

        Args:
            url: URL HTTP(S)-эндпойнта вашего бота.

        Returns:
            Unsubscribed: Результат отписки.
        """

        return await UnsubscribeWebhook(
            bot=self,
            url=url,
        ).fetch()

    async def delete_webhook(self) -> None:
        """
        Удаляет все подписки на Webhook.

        https://dev.max.ru/docs-api/methods/DELETE/subscriptions

        Returns:
            None
        """

        subs = await self.get_subscriptions()
        if subs.subscriptions:
            for sub in subs.subscriptions:
                await self.unsubscribe_webhook(sub.url)
                logger_bot.info("Удалена подписка на Webhook: %s", sub.url)
