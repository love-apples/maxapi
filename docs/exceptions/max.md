# Max Exceptions

::: maxapi.exceptions
    options:
      show_root_heading: false
      members_order: source
      filters:
        - "!.*"
        - "^InvalidToken$"
        - "^MaxConnection$"
        - "^MaxUploadFileFailed$"
        - "^MaxIconParamsException$"
        - "^MaxApiError$"

## Ошибка операции при HTTP 200

При [редактировании сообщения](../methods/edit_message.md), удалении
сообщения, подписке на вебхук и некоторых операциях с чатами MAX может
вернуть HTTP 200 и `success=false`. Проверяйте `result.success` и
используйте строковый `result.code` для выбора действия. Поля `code` и
`message` могут отсутствовать, в таком случае их значение равно `None`.

У исключения `MaxApiError` поле `code` по-прежнему содержит HTTP-статус.
См. [историю изменений MAX](https://dev.max.ru/docs-api/changelog-api/).
