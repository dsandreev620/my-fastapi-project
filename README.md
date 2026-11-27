# my-fastapi-project

Два микросервиса на FastAPI с хранением данных в SQLite, упакованные в Docker.

## Состав проекта

- `todo_app` — CRUD-сервис для списка задач.
- `shorturl_app` — сервис сокращения URL с редиректом и статистикой.

Оба сервиса хранят базу данных в директории `/app/data`, которая подключается как Docker-том, для сохранения данных между перезапусками контейнеров.

## Локальный запуск

Для каждого сервиса нужно создать виртуальное окружение и установить зависимости:

```
python -m venv .venv
.venv\Scripts\activate 
pip install -r requirements.txt
uvicorn main:app --reload 
```

ToDo-сервис запустится на http://127.0.0.1:8000. Для запуска ShortURL-сервиса нужно использовать другой порт:

`uvicorn main:app --reload --port 8001`

### Проверка shorturl_app: 

1. Открыть в браузере http://127.0.0.1:8000/docs.
2. Найти блок `POST /shorten`, нажать на него, затем кнопку `Try it out`.
3. В поле `Request body` вставить ссылку`{"url": "https://..."}`и нажать `Execute`. В ответе `(Response body)` будет сгенерированный `short_id`.
4. Скопировть этот `short_id` и проверить эндпоинт `GET /stats/{short_id}`, вставив его в поле `short_id`.
5. Проверить редирект через `GET /{short_id}` или добавить `short_id` в конце адреса http://127.0.0.1:8000/.

### Проверка todo_app:

1. Открыть http://127.0.0.1:8001/docs.
2. Через `POST /items` создай задачу: `{"title": "название задачи", "description": "описание задачи", "completed": false или true}`.
3. В `GET /items` проверить регистрацию задачи в списке.
4. В `GET /items/{item_id}` можно проверить список задач.
5. В `PUT /items/{item_id}` обновить название, описание и статус задачи.
6. `DELETE /items/{item_id}` для удаления задачи по {item_id}.

## Запуск через Docker

Создать именованные тома:
```
docker volume create todo_data
docker volume create shorturl_data
```
Запустить контейнеры:
```
docker run -d -p 8000:80 -v todo_data:/app/data dsandreev620/todo-service:latest
```
```
docker run -d -p 8001:80 -v shorturl_data:/app/data dsandreev620/shorturl-service:latest
```
После запуска документация Swagger доступна по адресам:

- ToDo: http://localhost:8000/docs
- ShortURL: http://localhost:8001/docs

Данные сохраняются в томах `todo_data` и `shorturl_data` и не удаляются после остановки или удаления контейнеров.

## Ссылки:

- GitHub: https://github.com/dsandreev620/my-fastapi-project
- Docker Hub (todo): https://hub.docker.com/r/dsandreev620/todo-service
- Docker Hub (shorturl): https://hub.docker.com/r/dsandreev620/shorturl-service