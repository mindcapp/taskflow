# Справочник API
Локальный адрес: http://127.0.0.1:5050. Для запросов с телом используйте Content-Type: application/json. Идентификаторы — целые числа. Ответ содержит JSON, кроме успешного удаления.

| Метод | Путь | Входные данные или действие | Успех |
|---|---|---|---|
| GET | /tasks | Все задачи в порядке id | 200 |
| GET | /tasks/{id} | Одна задача | 200 |
| POST | /tasks | title, project_id, необязательно status | 201 |
| PUT | /tasks/{id} | Изменяемые поля задачи | 200 |
| DELETE | /tasks/{id} | Удалить задачу и её комментарии | 204 |
| POST | /projects | name | 201 |
| GET | /projects/{id}/tasks | Задачи одного проекта | 200 |
| POST | /tasks/{id}/comments | text | 201 |
| GET | /tasks/{id}/comments | Комментарии задачи | 200 |
| POST | /auth/register | username, email, password | 201 |
| POST | /auth/login | email, password | 200 |

Статусы задачи: open, in_progress, done. Неверные поля дают 400, ошибка входа — 401, отсутствующий ресурс — 404, повторный проект или учётная запись — 409. Вход подтверждает пароль без выдачи токена.

Пример создания задачи после заполнения базы:
```json
{"title":"Проверить сборку","project_id":1,"status":"open"}
```
