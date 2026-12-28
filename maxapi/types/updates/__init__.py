from typing import Annotated

from pydantic import Field, TypeAdapter

from ...types.updates.bot_added import BotAdded
from ...types.updates.bot_admin_permissions_changed import (
    BotAdminPermissionsChanged,
)
from ...types.updates.bot_removed import BotRemoved
from ...types.updates.bot_started import BotStarted
from ...types.updates.bot_stopped import BotStopped
from ...types.updates.chat_title_changed import ChatTitleChanged
from ...types.updates.comment_created import CommentCreated
from ...types.updates.comment_edited import CommentEdited
from ...types.updates.comment_removed import CommentRemoved
from ...types.updates.dialog_cleared import DialogCleared
from ...types.updates.dialog_muted import DialogMuted
from ...types.updates.dialog_unmuted import DialogUnmuted
from ...types.updates.message_callback import MessageCallback
from ...types.updates.message_chat_created import MessageChatCreated
from ...types.updates.message_created import MessageCreated
from ...types.updates.message_edited import MessageEdited
from ...types.updates.message_removed import MessageRemoved
from ...types.updates.scheduled_message import (
    ScheduledMessageCreated,
    ScheduledMessageEdited,
    ScheduledMessageFailed,
    ScheduledMessageRemoved,
)
from ...types.updates.user_added import UserAdded
from ...types.updates.user_removed import UserRemoved
from .dialog_removed import DialogRemoved

UNKNOWN_UPDATE_DISCLAIMER = (
    "Получен неизвестный тип обновления: {update_type}. "
    "Убедитесь, что используете актуальную версию maxapi. "
    "Если проблема сохраняется, создайте issue в репозитории проекта: "
    "https://github.com/love-apples/maxapi/issues "
    "с описанием как воспроизвести проблему. "
    "Payload события: {event_json}"
)

MALFORMED_UPDATE_DISCLAIMER = (
    "Получено обновление известного типа '{update_type}' с "
    "некорректным содержимым, оно будет пропущено. "
    "Убедитесь, что используете актуальную версию maxapi. "
    "Если проблема сохраняется, создайте issue в репозитории проекта: "
    "https://github.com/love-apples/maxapi/issues "
    "с описанием как воспроизвести проблему. "
    "Payload события: {event_json}"
)

UNSUPPORTED_MESSAGE_UPDATE_DISCLAIMER = (
    "Получено обновление известного типа 'message_created' с "
    "некорректным содержимым, оно будет пропущено. "
    "Это может быть неподдерживаемое сообщение на стороне MAX"
    " — напишите в поддержку partner_support@max.ru "
    "с описанием как воспроизвести проблему. "
    "Payload события: {event_json}"
)

UpdateUnion = Annotated[
    BotAdded
    | BotAdminPermissionsChanged
    | BotRemoved
    | BotStarted
    | BotStopped
    | ChatTitleChanged
    | CommentCreated
    | CommentEdited
    | CommentRemoved
    | DialogCleared
    | DialogMuted
    | DialogRemoved
    | DialogUnmuted
    | MessageCallback
    | MessageChatCreated
    | MessageCreated
    | MessageEdited
    | MessageRemoved
    | ScheduledMessageCreated
    | ScheduledMessageEdited
    | ScheduledMessageRemoved
    | ScheduledMessageFailed
    | UserAdded
    | UserRemoved,
    Field(discriminator="update_type"),
]

UpdateUnionAdapter: TypeAdapter = TypeAdapter(UpdateUnion)
