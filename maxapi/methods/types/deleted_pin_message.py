from pydantic import BaseModel


class DeletedPinMessage(BaseModel):
    """
    Ответ API при удалении закрепленного в чате сообщения.

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или ошибка.
    """

    success: bool
    message: str | None = None
    code: str | None = None
