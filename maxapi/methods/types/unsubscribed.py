from pydantic import BaseModel


class Unsubscribed(BaseModel):
    """
    Результат отписки от обновлений на Webhook

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или ошибка.
    """

    success: bool
    message: str | None = None
    code: str | None = None
