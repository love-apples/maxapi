# Отложенные сообщения и посты

MAX хранит сообщение до отправки. Работающий процесс бота в момент отправки
не требуется. Для создания укажите одного адресата (`chat_id` либо `user_id`),
содержимое и время в будущем. SDK принимает `datetime` или целое число
миллисекунд Unix. Для `datetime` рекомендуется явно указывать часовой пояс.

```python
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from maxapi import Bot


async def schedule(bot: Bot, chat_id: int) -> None:
    when = datetime.now(timezone.utc) + timedelta(hours=2)
    key = uuid4()
    result = await bot.send_scheduled_message(
        chat_id=chat_id,
        text="Встреча через час",
        scheduled_at=when,
        idempotency_key=key,
    )
    if result.message.body is None:
        return
    mid = result.message.body.mid
    updated = await bot.edit_scheduled_message(
        mid,
        text="Встреча через полчаса",
        scheduled_at=when + timedelta(minutes=30),
    )
    if updated.body is not None:
        current = await bot.get_scheduled_message(updated.body.mid)
        print(current.scheduled_at)
```

При создании SDK автоматически формирует `Idempotency-key` и использует
его во всех попытках одного запроса. Для повторного вызова из приложения
сохраните UUID v4 до первого запроса и передайте его снова. Для нового
сообщения нужен новый ключ.

- Для получения списка вызовите `await bot.get_scheduled_messages(chat_id=chat_id, count=10)`.
  Сообщения находятся в `.messages`. Доступны фильтры `before` и `after`.
  Вместо чата можно передать `message_ids=[mid1, mid2]` (до 50 ID).
- При редактировании укажите время отправки. Пропущенный параметр
  `attachments` сохраняет вложения, пустой список удаляет их.
  После переноса времени используйте новый `body.mid` из ответа.
- Для отмены вызовите `await bot.delete_scheduled_message(mid)`
  и проверьте `result.success`.
- Срок до отправки ограничен 365 днями с момента создания. Срок и права
  бота проверяет MAX. Для постов в канале оставьте уведомления включёнными.

## События

В [диспетчере](../dispatcher.md) доступны четыре обработчика.
MAX пока описывает доставку этих событий для отложенных постов в каналах.

| Декоратор | Данные события |
| --- | --- |
| `@dp.scheduled_message_created()` | `event.message`, локаль при наличии |
| `@dp.scheduled_message_edited()` | `event.message` после изменения |
| `@dp.scheduled_message_removed()` | `message_id`, `chat_id`, `user_id` |
| `@dp.scheduled_message_failed()` | Те же ID и `reason`, код 1 означает исчерпание попыток |

Если подписка ограничена по типам, добавьте соответствующие значения
[UpdateType](../enums/update.md) в [подписку](../methods/subscribe_webhook.md).
При фактической отправке приходит `message_created`. Для дальнейших действий
используйте ID из этого события и методы обычных сообщений.

См. [методы Bot](../bot.md), [отправку постов в MAX](https://dev.max.ru/docs-api/use-cases/scheduled-messages/)
и [справочник событий MAX](https://dev.max.ru/docs-api/objects/Update).
