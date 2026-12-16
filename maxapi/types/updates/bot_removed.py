from typing import TYPE_CHECKING, Literal

from ...enums.update import UpdateType
from ...types.users import User
from .base_update import BaseUpdate

if TYPE_CHECKING:
    from ...bot import Bot


class BotRemoved(BaseUpdate):
    """
    Обновление, сигнализирующее об удалении бота из чата.

    Attributes:
        chat_id: Идентификатор чата, из которого удалён бот.
        user: Пользователь, который удалил бота. MAX API может
            не передавать это поле.
        is_channel: Указывает, был ли бот удалён из канала.
    """

    chat_id: int
    user: User | None = None
    is_channel: bool
    update_type: Literal[UpdateType.BOT_REMOVED] = UpdateType.BOT_REMOVED

    if TYPE_CHECKING:
        bot: Bot | None  # pyright: ignore[reportGeneralTypeIssues]

    def get_ids(self) -> tuple[int | None, int | None]:
        user_id = self.user.user_id if self.user is not None else None
        return self.chat_id, user_id
