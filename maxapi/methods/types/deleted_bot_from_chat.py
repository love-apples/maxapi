from pydantic import BaseModel


class DeletedBotFromChat(BaseModel):
    """
    Ответ API при удалении бота из чата.

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или ошибка.
    """

    success: bool
    message: str | None = None
    code: str | None = None
