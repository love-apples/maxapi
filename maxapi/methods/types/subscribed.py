from pydantic import BaseModel


class Subscribed(BaseModel):
    """
    Результат подписки на обновления на Webhook

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или ошибка.
    """

    success: bool
    message: str | None = None
    code: str | None = None
