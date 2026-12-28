from pydantic import BaseModel


class RemovedMemberChat(BaseModel):
    """
    Ответ API при удалении участника из чата.

    Attributes:
        success: Статус успешности операции.
        code: Код ошибки MAX при неуспешной операции.
        message: Дополнительное сообщение или описание ошибки.
    """

    success: bool
    message: str | None = None
    code: str | None = None
