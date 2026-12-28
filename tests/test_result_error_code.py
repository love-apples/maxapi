"""Коды ошибок бизнес-операций в ответах HTTP 200."""

import pytest
from maxapi.methods.types.added_members_chat import AddedMembersChat
from maxapi.methods.types.deleted_bot_from_chat import DeletedBotFromChat
from maxapi.methods.types.deleted_message import DeletedMessage
from maxapi.methods.types.deleted_pin_message import DeletedPinMessage
from maxapi.methods.types.edited_message import EditedMessage
from maxapi.methods.types.removed_member_chat import RemovedMemberChat
from maxapi.methods.types.sended_action import SendedAction
from maxapi.methods.types.subscribed import Subscribed
from maxapi.methods.types.unsubscribed import Unsubscribed


@pytest.mark.parametrize(
    "model",
    [
        AddedMembersChat,
        DeletedBotFromChat,
        DeletedMessage,
        DeletedPinMessage,
        EditedMessage,
        RemovedMemberChat,
        SendedAction,
        Subscribed,
        Unsubscribed,
    ],
)
def test_result_error_code(model):
    """Сохраняем строковый код, в том числе без пояснения message."""
    result = model.model_validate({"success": False, "code": "chat.denied"})
    assert result.success is False
    assert result.code == "chat.denied"
    assert result.model_dump()["code"] == "chat.denied"
    assert result.message is None
    assert model(success=True).code is None
    assert model(success=False, message="error").code is None
