# Lab 3. Kubernetes

Локальный кластер kind называется `lab3`, контекст `kubectl` — `kind-lab3`, нода — `lab3-control-plane`. Nextcloud и PostgreSQL запускаются в namespace `lab3`.

## Манифесты

- [00-namespace.yaml](k8s/00-namespace.yaml) создает namespace `lab3`.
- [postgres.yaml](k8s/postgres.yaml) создает Deployment PostgreSQL и Service. Имя базы задано в ConfigMap , а юзер и пароль вынесены в Secret. PostgreSQL хранит данные в томе `emptyDir`.
- [nextcloud.yaml](k8s/nextcloud.yaml) создает ConfigMap, Secret и Deployment Nextcloud. Все настройки Nextcloud вынесены в ConfigMap. Данные администратора передаются через Secret `nextcloud-secret`. В манифестах используются учетные данные локального стенда.

У Nextcloud настроены две проверки: `readinessProbe` проверяет готовность принимать запросы, а `livenessProbe` проверяет, отвечает ли приложение. 

## Ход работы

```bash
"$HOME/.local/bin/kind-darwin-arm64" create cluster --name lab3 --wait 120s
kubectl --context kind-lab3 get nodes
```

```bash
docker image inspect postgres:16-alpine >/dev/null 2>&1 || docker pull postgres:16-alpine
docker image inspect nextcloud:32-apache >/dev/null 2>&1 || docker pull nextcloud:32-apache
docker image save --platform linux/arm64 postgres:16-alpine nextcloud:32-apache \
  | docker exec --privileged -i lab3-control-plane \
    ctr --namespace=k8s.io images import --platform linux/arm64 --snapshotter=overlayfs -
```

```bash
kubectl --context kind-lab3 apply -f k8s/00-namespace.yaml
kubectl --context kind-lab3 apply -f k8s/postgres.yaml
kubectl --context kind-lab3 -n lab3 rollout status deployment/postgres --timeout=180s
kubectl --context kind-lab3 apply -f k8s/nextcloud.yaml
kubectl --context kind-lab3 -n lab3 rollout status deployment/nextcloud --timeout=300s
kubectl --context kind-lab3 -n lab3 get deployments,pods,services,configmaps,secrets
```

Для доступа к веб интерфейсу nextcloud по адресу http://127.0.0.1:18123:

```bash
kubectl --context kind-lab3 -n lab3 port-forward deployment/nextcloud 18123:80
```

## Скриншоты

1. `screenshots/img1.jpg` — вывод `kubectl get nodes` и `kubectl -n lab3 get deployments,pods,services,configmaps,secrets`. 
2. `screenshots/img2.jpg` — запущенный Nextcloud

## Ответы на вопросы

**Важен ли порядок выполнения этих манифестов? Почему?** Да, частично. Сначала обязательно создается namespace. Далее для запуска PostgreSQL нужны его ConfigMap и Secret. А Nextcloud запускаем полсе поднятия и готовности БД.

**Что (и почему) произойдет, если отскейлить количество реплик postgres-deployment в 0, затем обратно 1, после чего попробовать снова зайти на Nextcloud?** Если уменьшить число реплик PostgreSQL до нуля, то его под удалится вместе с временным томом. Когда вернем одну реплику, то БД запустится с пустой базой, именно поэтому войти в Nextcloud под старой учеткой не удасться.