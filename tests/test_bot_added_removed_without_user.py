"""События bot_added/bot_removed без поля user.

С 10.12.2026 MAX API перестаёт передавать объект ``user`` в этих
событиях. Такие события не должны отбрасываться при парсинге.
"""

import pytest
from maxapi import Bot
from maxapi.methods.types.getted_updates import get_update_model
from maxapi.types.updates.bot_added import BotAdded
from maxapi.types.updates.bot_removed import BotRemoved


@pytest.mark.parametrize(
    ("update_type", "model"),
    [("bot_added", BotAdded), ("bot_removed", BotRemoved)],
)
async def test_event_without_user_is_parsed(
    mock_bot_token, update_type, model
):
    bot = Bot(token=mock_bot_token, auto_requests=False)
    raw = {
        "update_type": update_type,
        "timestamp": 1765324800000,
        "chat_id": 123,
        "is_channel": True,
    }

    event = await get_update_model(raw, bot)

    assert isinstance(event, model)
    assert event.user is None
    assert event.get_ids() == (123, None)
