from pydantic import BaseModel

from ...enums.add_chat_members_error_code import (
    AddChatMembersErrorCode,
)


class FailedUserDetails(BaseModel):
    """
    Детали ошибки добавления пользователя в групповой чат.

    Attributes:
        error_code: Код ошибки.
        user_ids: Список ID пользователей, для которых произошла
            ошибка.
    """

    error_code: AddChatMembersErrorCode
    user_ids: list[int]


class AddedMembersChat(BaseModel):
    """
    Ответ API при добавлении списка пользователей в групповой чат.

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или ошибка.
    """

    success: bool
    message: str | None = None
    code: str | None = None
    failed_user_ids: list[int] | None = None
    failed_user_details: list[FailedUserDetails] | None = None
