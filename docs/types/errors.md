# Error Types

Типы ошибок находятся в модуле [exceptions](../exceptions/max.md).

## ErrorEvent

`ErrorEvent` передаётся в обработчики, зарегистрированные через
`Dispatcher.errors` или `Router.errors`.

::: maxapi.types.error_event
    options:
      show_root_heading: false
      members_order: source

См. также:
- [Max Exceptions](../exceptions/max.md) - основные исключения API
- [Dispatcher Exceptions](../exceptions/dispatcher.md) - исключения диспетчера
- [Download File Exception](../exceptions/download_file.md) - исключения загрузки файлов

## Ручная обработка событий

При вызове [диспетчера](../dispatcher.md) из своего вебхука можно получить
необработанное исключение через `await dp.handle(update, propagate_errors=True)`.
Сначала диспетчер вызывает подходящие обработчики ошибок роутера и диспетчера.
Если они обработали исключение, вызов завершается как обычно.

У `HandlerException` и `MiddlewareException` исходное исключение доступно
в `.cause`. Если во время обработки ошибки не удалось прочитать данные FSM,
в `memory_context["data"]` будет пустой словарь. Ошибка чтения состояния
до запуска middleware передаётся без обёртки.

При включённом флаге необработанную ошибку логирует вызывающий код.
По умолчанию диспетчер сам логирует её и завершает вызов без проброса.
