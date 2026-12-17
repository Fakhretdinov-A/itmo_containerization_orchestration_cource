# LAB1
## Реализовано веб-приложение "Список задач" на Flask'е с хранением данных через sqlite.
### Команды для сборки и запуска:
(с монтированием volum'ов)
```bash
docker build -f Dockerfile.bad -t lab1-bad-image .
docker build -t lab1-good-image .

docker run -d --name lab1-bad \
  -p 127.0.0.1:18120:8000 \
  --mount type=volume,source=lab1-bad-data,target=/data \
  lab1-bad-image

docker run -d --name lab1-good \
  -p 127.0.0.1:18121:8000 \
  --mount type=volume,source=lab1-good-data,target=/data \
  lab1-good-image
```

### Ошибки в плохом docker файле
1. WORKDIR app задает относительный путь, а не абсолютный
2. Исходники копируются перед pip install + pip install сохраняет кэш скачанных пакетов
3. Приложение запускается от root
4. Команда запуска задана в shell-форме


### Две плохие практики при использовании контейнера

1. Хранить базу SQLite напрямую в контейнере без отдельного тома

2. Запускать контейнер без ограничений по CPU и памяти на общем сервере