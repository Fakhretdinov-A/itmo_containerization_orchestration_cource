# Lab 4. More Kubernetes

Список задач из Lab 1 и Lab 2 разворачивается в namespace `lab4` кластера kind `lab3`. Веб-приложение и PostgreSQL работают в отдельных Deployment.

| Ресурс | Назначение |
| --- | --- |
| `Deployment/tasks-app` | Запускает собственный образ `itmo-tasks:lab4`. Init-контейнер `init-db` ждет PostgreSQL и создает таблицу задач перед запуском веб-сервера |
| `Deployment/tasks-db` | Запускает PostgreSQL и монтирует PVC `tasks-db-data` в `/var/lib/postgresql/data` |
| `Service/tasks-db` | Дает приложению постоянный адрес базы `tasks-db:5432` внутри namespace |
| `ConfigMap/tasks-db-config` и `Secret/tasks-db-secret` | Задают имя базы и учетные данные PostgreSQL |
| `ConfigMap/tasks-app-config` и `Secret/tasks-app-secret` | Передают адрес базы и учетные данные приложению и init-контейнеру |

`/live` проверяет, что HTTP-процесс работает. `/ready` дополнительно читает таблицу задач. При недоступности базы под теряет готовность, а веб-процесс может продолжать работу.

## Ход работы

### Сборка образа

```bash
docker build --provenance=false -t itmo-tasks:lab4 ../lab1
"$HOME/.local/bin/kind-darwin-arm64" load docker-image itmo-tasks:lab4 --name lab3
```

### Запуск

Применяем namespace, настройки и манифест базы. После готовности БД, запускаем приложение. Init-контейнер создаст таблицу и завершится, затем стартует веб-сервер.

```bash
kubectl --context kind-lab3 apply -f k8s/00-namespace.yaml
kubectl --context kind-lab3 apply -f k8s/config.yaml -f k8s/postgres.yaml
kubectl --context kind-lab3 -n lab4 rollout status deployment/tasks-db --timeout=180s
kubectl --context kind-lab3 apply -f k8s/app.yaml
kubectl --context kind-lab3 -n lab4 rollout status deployment/tasks-app --timeout=180s
kubectl --context kind-lab3 -n lab4 get deployments,pods,services,pvc,configmaps,secrets
kubectl --context kind-lab3 -n lab4 logs deployment/tasks-app -c init-db
```

Для доступа к веб интерфейсу по адресу http://127.0.0.1:18124:

```bash
kubectl --context kind-lab3 -n lab4 port-forward deployment/tasks-app 18124:8000
```

## Проверка сохранения данных

После добавления задачи можно пересоздать под с БД и убедиться, что список задач полностью на месте:

```bash
kubectl --context kind-lab3 -n lab4 scale deployment/tasks-db --replicas=0
kubectl --context kind-lab3 -n lab4 wait --for=delete pod \
  -l app.kubernetes.io/name=tasks-db --timeout=120s
kubectl --context kind-lab3 -n lab4 scale deployment/tasks-db --replicas=1
kubectl --context kind-lab3 -n lab4 rollout status deployment/tasks-db --timeout=180s
kubectl --context kind-lab3 -n lab4 wait --for=condition=Ready pod \
  -l app.kubernetes.io/name=tasks-app --timeout=60s
```

## Скриншоты

1. `screenshots/img1.jpg` — вывод `kubectl get deployments,pods,services,pvc,configmaps,secrets` и лог `init-db`. Оба деплоймент готовы, сервис доступен внутри кластера.
2. `screenshots/img2.png` — список задач
