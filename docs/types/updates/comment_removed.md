# CommentRemoved

::: maxapi.types.updates.comment_removed
    options:
      show_root_heading: false
      members_order: source

Для комментария от имени канала MAX может пропустить `user_id` или
передать `null`. В обоих случаях `event.user_id` и `event.from_user`
равны `None`. Обращение за данными участника не выполняется.
См. [историю изменений MAX](https://dev.max.ru/docs-api/changelog-api/).
