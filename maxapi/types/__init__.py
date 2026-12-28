from typing import TYPE_CHECKING, Any

__all__ = [
    "Attachment",
    "AttachmentPayload",
    "AttachmentUpload",
    "BotAdded",
    "BotAdminPermissionsChanged",
    "BotCommand",
    "BotRemoved",
    "BotStarted",
    "BotStopped",
    "ButtonsPayload",
    "Callback",
    "CallbackButton",
    "Chat",
    "ChatAdmin",
    "ChatButton",
    "ChatMember",
    "ChatRef",
    "ChatTitleChanged",
    "Chats",
    "ClipboardButton",
    "Command",
    "CommandStart",
    "CommentCreated",
    "CommentEdited",
    "CommentLinkedMessage",
    "CommentMessage",
    "CommentMessageBody",
    "CommentRemoved",
    "Comments",
    "ContactAttachmentPayload",
    "ContactAttachmentRequestPayload",
    "DeleteScheduledMessageResult",
    "DeletedComment",
    "DialogCleared",
    "DialogMuted",
    "DialogRemoved",
    "DialogUnmuted",
    "EditedComment",
    "ErrorEvent",
    "FromUserRef",
    "Icon",
    "InputMedia",
    "InputMediaBuffer",
    "LazyRef",
    "LinkButton",
    "LinkedMessage",
    "MarkupElement",
    "MarkupLink",
    "MarkupUserMention",
    "Message",
    "MessageBody",
    "MessageButton",
    "MessageCallback",
    "MessageChatCreated",
    "MessageCreated",
    "MessageEdited",
    "MessageRemoved",
    "MessageStat",
    "Messages",
    "NewMessageLink",
    "OpenAppButton",
    "OtherAttachmentPayload",
    "PhotoAttachmentPayload",
    "PhotoAttachmentRequestPayload",
    "PhotoToken",
    "Recipient",
    "RequestContactButton",
    "RequestGeoLocationButton",
    "ScheduledMessage",
    "ScheduledMessageCreated",
    "ScheduledMessageEdited",
    "ScheduledMessageFailed",
    "ScheduledMessageRemoved",
    "ScheduledMessages",
    "SendScheduledMessageResult",
    "SendedComment",
    "SendedMessage",
    "ShareAttachmentPayload",
    "StickerAttachmentPayload",
    "StickerAttachmentRequestPayload",
    "Subscription",
    "UpdateUnion",
    "User",
    "UserAdded",
    "UserRemoved",
]

from ..filters.command import Command, CommandStart
from ..types.attachments.attachment import (
    Attachment,
    ButtonsPayload,
    ContactAttachmentPayload,
    ContactAttachmentRequestPayload,
    OtherAttachmentPayload,
    PhotoAttachmentPayload,
    ShareAttachmentPayload,
    StickerAttachmentPayload,
    StickerAttachmentRequestPayload,
)
from ..types.attachments.buttons.callback_button import CallbackButton
from ..types.attachments.buttons.chat_button import ChatButton
from ..types.attachments.buttons.clipboard_button import ClipboardButton
from ..types.attachments.buttons.link_button import LinkButton
from ..types.attachments.buttons.message_button import MessageButton
from ..types.attachments.buttons.open_app_button import OpenAppButton
from ..types.attachments.buttons.request_contact import RequestContactButton
from ..types.attachments.buttons.request_geo_location_button import (
    RequestGeoLocationButton,
)
from ..types.attachments.image import PhotoAttachmentRequestPayload, PhotoToken
from ..types.attachments.upload import AttachmentPayload, AttachmentUpload
from ..types.callback import Callback
from ..types.chats import Chat, ChatMember, Chats, Icon
from ..types.command import BotCommand
from ..types.comment import (
    CommentLinkedMessage,
    CommentMessage,
    CommentMessageBody,
    Comments,
)
from ..types.error_event import ErrorEvent
from ..types.fetchable import ChatRef, FromUserRef, LazyRef
from ..types.message import (
    LinkedMessage,
    MarkupElement,
    MarkupLink,
    MarkupUserMention,
    Message,
    MessageBody,
    Messages,
    MessageStat,
    NewMessageLink,
    Recipient,
)
from ..types.scheduled_message import ScheduledMessage, ScheduledMessages
from ..types.subscription import Subscription
from ..types.updates import UpdateUnion
from ..types.updates.bot_added import BotAdded
from ..types.updates.bot_admin_permissions_changed import (
    BotAdminPermissionsChanged,
)
from ..types.updates.bot_removed import BotRemoved
from ..types.updates.bot_started import BotStarted
from ..types.updates.bot_stopped import BotStopped
from ..types.updates.chat_title_changed import ChatTitleChanged
from ..types.updates.comment_created import CommentCreated
from ..types.updates.comment_edited import CommentEdited
from ..types.updates.comment_removed import CommentRemoved
from ..types.updates.dialog_cleared import DialogCleared
from ..types.updates.dialog_muted import DialogMuted
from ..types.updates.dialog_removed import DialogRemoved
from ..types.updates.dialog_unmuted import DialogUnmuted
from ..types.updates.message_callback import MessageCallback
from ..types.updates.message_chat_created import MessageChatCreated
from ..types.updates.message_created import MessageCreated
from ..types.updates.message_edited import MessageEdited
from ..types.updates.message_removed import MessageRemoved
from ..types.updates.scheduled_message import (
    ScheduledMessageCreated,
    ScheduledMessageEdited,
    ScheduledMessageFailed,
    ScheduledMessageRemoved,
)
from ..types.updates.user_added import UserAdded
from ..types.updates.user_removed import UserRemoved
from ..types.users import ChatAdmin, User
from .input_media import InputMedia, InputMediaBuffer

if TYPE_CHECKING:
    from ..methods.types.deleted_comment import DeletedComment
    from ..methods.types.edited_comment import EditedComment
    from ..methods.types.scheduled_message import (
        DeleteScheduledMessageResult,
        SendScheduledMessageResult,
    )
    from ..methods.types.sended_comment import SendedComment
    from ..methods.types.sended_message import SendedMessage

# Модели ответов методов реэкспортируются лениво, чтобы не создавать
# циклический импорт maxapi.types -> maxapi.methods.types во время
# инициализации пакета.
_LAZY_METHOD_TYPES = {
    "DeleteScheduledMessageResult": "scheduled_message",
    "SendScheduledMessageResult": "scheduled_message",
    "DeletedComment": "deleted_comment",
    "EditedComment": "edited_comment",
    "SendedComment": "sended_comment",
    "SendedMessage": "sended_message",
}


def __getattr__(name: str) -> Any:
    module_name = _LAZY_METHOD_TYPES.get(name)
    if module_name is not None:
        import importlib  # noqa: PLC0415

        module = importlib.import_module(
            f"..methods.types.{module_name}", __name__
        )
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
