# Lab 2


## Запуск и проверка

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
docker compose logs init
```

## Описание
- `build.context: ../lab1` указывает на исходники
- `command` выбирает режим `init` или `serve`. Первый создает схему, второй запускает сервер.
- `depends_on` связывает запуски. `service_healthy` ждет, когда `pg_isready` подтвердит готовность PostgreSQL. `service_completed_successfully` ждет код выхода `0` от `init`. У `app` своя HTTP-проверка `/ready`, которая читает таблицу задач.
- `tasks-net` — явно заданная общая сеть.
- `.env` задает параметры PostgreSQL и внешний порт.
- выставлены `pull_policy`

## Ответы на вопросы

1. Да, можно. Задав:
```yml
deploy:
  resources:
    limits:
      cpus: "0.50"
      memory: 512M
```
2. Если использовать `docker compose up -d --no-deps app`, то будет запущена только`app` и будут пропущен запуск зависимостей. Имеет смысл только, когда все остальные части сервиса были подняты до этого.
