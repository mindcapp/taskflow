# TaskFlow
## О проекте
Учебный REST API для задач и проектов. Состояние хранится в SQLite.
## Возможности
Проекты, CRUD задач, комментарии, регистрация и проверка пароля.
## Установка
Клонируйте репозиторий:
```sh
git clone https://github.com/mindcapp/taskflow.git
cd taskflow
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
В Windows PowerShell используйте .venv\Scripts\Activate.ps1.
## Запуск
```sh
python -m backend.seed
python -m flask --app backend.app run --port 5050
```
База находится в instance/taskflow.db; HTTP-сервер доступен на http://127.0.0.1:5050.
## API
[Справочник маршрутов](docs/API.md). Импортируйте JSON из postman и запустите коллекцию целиком после seed.
## CI
[Конфигурация проверок](.github/workflows/ci.yml). После публикации откройте вкладку Actions репозитория.
## Публикация документации
В Settings → Pages выберите Deploy from a branch → main → /docs.

## Проверка API
`python -m scripts.check_api` проверяет запросы из коллекции Postman на временной SQLite-базе, а также JSON для HTTP 500 и формат сохранённого хеша. В Actions результат прогона сохраняется как артефакт `taskflow-api-results`.
