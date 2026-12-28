# SubscribeWebhook

::: maxapi.methods.subscribe_webhook
    options:
      show_root_heading: false
      members_order: source

Для [подписки MAX](https://dev.max.ru/docs-api/methods/POST/subscriptions)
передавайте публичный HTTPS-адрес без порта. MAX подключается на порт 443.
Если задан `secret`, используйте от 5 до 256 латинских букв, цифр, дефисов
или подчёркиваний. При нарушении этих условий метод вызывает `ValueError`
до отправки запроса. Для HTTP это заменяет прежнее предупреждение.
Локальный порт [обработчика вебхука](../guides/webhook_vs_polling.md)
за обратным прокси может отличаться.
