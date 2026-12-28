"""Контракт /scheduled-messages и доставка событий без обращения к MAX."""

from datetime import datetime, timezone
from json import dumps
from unittest.mock import AsyncMock, Mock
from uuid import UUID, uuid4

import pytest
from maxapi.enums.parse_mode import TextFormat
from maxapi.enums.upload_type import UploadType
from maxapi.exceptions.max import MaxApiError
from maxapi.methods.types.getted_updates import process_update_webhook
from maxapi.types import (
    DeleteScheduledMessageResult,
    ScheduledMessage,
    SendScheduledMessageResult,
)
from maxapi.types.attachments import AttachmentUpload
from maxapi.types.input_media import InputMediaBuffer

from tests.conftest import setup_dispatcher_for_handle

AT = 1900000000000
WHEN = datetime.fromtimestamp(AT / 1000, tz=timezone.utc)
MESSAGE = {
    "recipient": {"chat_id": -10, "chat_type": "channel"},
    "timestamp": 1,
    "scheduled_at": AT,
    "body": {"mid": "mid.new", "seq": 1, "text": "новый текст"},
}


def response(data, status=200):
    return Mock(
        status=status,
        ok=status == 200,
        text=AsyncMock(return_value=dumps(data)),
    )


@pytest.fixture
def client(bot_with_session):
    bot_with_session.session.closed = False
    return bot_with_session


async def test_create(client):
    request = client.session.request
    request.return_value = response({"message": MESSAGE})
    key = uuid4()
    client.parse_mode = TextFormat.HTML
    result = await client.send_scheduled_message(
        scheduled_at=WHEN,
        user_id=10,
        text="новый текст",
        notify=False,
        disable_link_preview=False,
        idempotency_key=key,
    )
    args = request.call_args.kwargs
    assert args["method"] == "POST"
    assert args["url"] == client.api_url + "/scheduled-messages"
    assert args["params"] == {"user_id": 10, "disable_link_preview": "false"}
    assert args["headers"]["Idempotency-key"] == str(key)
    assert "Idempotency-key" not in client.headers
    assert args["json"] == {
        "text": "новый текст",
        "notify": False,
        "scheduled_at": AT,
        "format": "html",
    }
    assert isinstance(result, SendScheduledMessageResult)
    assert result.message.scheduled_at == AT
    assert result.message.bot is client


async def test_attachment_retry(client, monkeypatch):
    client.after_input_media_delay = client.after_upload_retry_delay = 0
    uploaded = AttachmentUpload(type="image", payload={"token": "uploaded"})
    upload = AsyncMock(return_value=uploaded)
    monkeypatch.setattr(
        "maxapi.methods._scheduled.process_input_media", upload
    )
    request = client.session.request
    request.side_effect = [
        response({"code": "attachment.not.ready"}, 400),
        response({"message": MESSAGE}),
    ]
    media = InputMediaBuffer(buffer=b"test", type=UploadType.IMAGE)
    await client.send_scheduled_message(
        chat_id=-10, scheduled_at=AT, attachments=[media]
    )
    upload.assert_awaited_once()
    first, second = request.await_args_list
    assert first.kwargs == second.kwargs
    assert UUID(first.kwargs["headers"]["Idempotency-key"]).version == 4
    assert first.kwargs["json"]["attachments"] == [uploaded.model_dump()]
    assert first.kwargs["params"] == {"chat_id": -10}


async def test_fetch_and_edit(client):
    request = client.session.request
    request.return_value = response(MESSAGE)
    msg = await client.get_scheduled_message("mid.new")
    assert request.call_args.kwargs["url"].endswith(
        "/scheduled-messages/mid.new"
    )
    assert request.call_args.kwargs["method"] == "GET"
    assert isinstance(msg, ScheduledMessage)
    updated = await client.edit_scheduled_message(
        "mid.old", scheduled_at=WHEN, attachments=[]
    )
    assert updated.body.mid == "mid.new"
    args = request.call_args.kwargs
    assert args["method"] == "PUT"
    assert args["params"] == {"message_id": "mid.old"}
    assert args["json"]["attachments"] == []
    assert args["json"]["scheduled_at"] == AT
    await client.edit_scheduled_message("mid.old", scheduled_at=AT)
    assert "attachments" not in request.call_args.kwargs["json"]


async def test_list(client):
    request = client.session.request
    request.return_value = response({"messages": [MESSAGE]})
    page = await client.get_scheduled_messages(
        chat_id=-10, before=WHEN, after=0, count=100
    )
    args = request.call_args.kwargs
    assert args["method"] == "GET"
    assert args["params"] == {
        "chat_id": -10,
        "before": AT,
        "after": 0,
        "count": 100,
    }
    assert page.messages[0].bot is client
    await client.get_scheduled_messages(message_ids=["a", "b"])
    assert request.call_args.kwargs["params"] == {"message_ids": "a,b"}
    assert client.params == {}


async def test_delete(client):
    request = client.session.request
    request.return_value = response({"success": False, "code": "chat.denied"})
    result = await client.delete_scheduled_message("mid.old")
    args = request.call_args.kwargs
    assert args["method"] == "DELETE"
    assert args["params"] == {"message_id": "mid.old"}
    assert isinstance(result, DeleteScheduledMessageResult)
    assert not result.success
    assert result.code == "chat.denied"


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"chat_id": 1, "user_id": 1},
        {"user_id": 1, "text": "x" * 4001},
        {"user_id": 1, "idempotency_key": UUID(int=0)},
    ],
)
async def test_invalid_create(client, kwargs):
    kwargs.setdefault("text", "текст")
    with pytest.raises(ValueError, match=r"chat_id|text|UUID"):
        await client.send_scheduled_message(scheduled_at=AT, **kwargs)
    client.session.request.assert_not_called()


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"chat_id": 1, "message_ids": ["id"]},
        {"message_ids": []},
        {"chat_id": 1, "count": 101},
        {"message_ids": ["a"] * 51},
    ],
)
async def test_invalid_list(client, kwargs):
    with pytest.raises(ValueError, match=r"chat_id|message_ids|count"):
        await client.get_scheduled_messages(**kwargs)
    client.session.request.assert_not_called()


@pytest.mark.parametrize("code", ["chat.denied", "attachment.not.ready"])
async def test_edit_error(client, code):
    client.after_upload_attempts = 2
    client.after_upload_retry_delay = 0
    client.session.request.return_value = response({"code": code}, 400)
    with pytest.raises(MaxApiError) as caught:
        await client.edit_scheduled_message("mid.old", scheduled_at=AT)
    assert caught.value.raw["code"] == code
    assert client.session.request.await_count == (
        2 if code == "attachment.not.ready" else 1
    )


@pytest.mark.parametrize("action", ["created", "edited", "removed", "failed"])
async def test_dispatch_scheduled_event(bot, dispatcher, action):
    bot.auto_requests = False
    update_type = "scheduled_message_" + action
    data = {"update_type": update_type, "timestamp": 1}
    if action in ("created", "edited"):
        data["message"] = MESSAGE
        expected = (-10, None)
    else:
        data.update(message_id="mid.new", chat_id=-10, user_id=42)
        expected = (-10, 42)
    if action == "failed":
        data["reason"] = 1
    event = await process_update_webhook(data, bot)
    assert event.get_ids() == expected
    assert event.chat.chat_id == -10
    if action == "failed":
        assert event.reason == 1
    if action in ("created", "edited"):
        assert event.message.bot is bot
    seen = []

    @getattr(dispatcher, update_type)()
    async def handle(event):
        seen.append(event)

    setup_dispatcher_for_handle(dispatcher, bot)
    await dispatcher.handle(event)
    assert seen == [event]


async def test_created_with_sender(bot, user_obj):
    """Получаем автора из сообщения, даже если MAX опустил время."""
    bot.auto_requests = True
    bot.get_chat_by_id = AsyncMock()
    bot.get_chat_member = AsyncMock()
    message = {**MESSAGE, "sender": user_obj.model_dump()}
    del message["scheduled_at"]
    event = await process_update_webhook(
        {
            "timestamp": 1,
            "update_type": "scheduled_message_created",
            "message": message,
        },
        bot,
    )
    assert event.get_ids() == (-10, user_obj.user_id)
    assert event.from_user is event.message.sender
    assert event.message.scheduled_at is None
    bot.get_chat_by_id.assert_awaited_once_with(-10)
    bot.get_chat_member.assert_not_called()
