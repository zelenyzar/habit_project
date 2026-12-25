# Трекер привычек

## Содержание:
1. Описание проекта
2. Установка
3. Использование проекта
4. Модели и их назначение
5. Основные эндпоинты API
6. Запуск фоновых задач и бота
7. Покрытие тестами
8. Настройка CI/CD и деплой на сервер

## Описание проекта
Проект запускается локально одной командой `docker compose up -d --build`
и автоматически разворачивается на удалённом сервере через GitHub Actions
(push в `main`).

Habit Tracker — веб‑сервис для отслеживания привычек. Пользователь создаёт привычки с указанием
действия, места, времени, периодичности и длительности. Для приятных привычек можно задать
вознаграждение или связать с другой приятной привычкой. Система отправляет напоминания в Telegram по
расписанию.

В проекте реализованы:
- регистрация и авторизация через JWT;
- CRUD привычек с валидациями;
- фоновые задачи (Celery) для отправки напоминаний;
- планировщик (celery-beat) для проверки привычек по расписанию;
- Telegram‑бот для привязки chat_id и получения уведомлений.


## Установка:
1. Клонируйте репозиторий:
    ```bash
    git clone https://github.com/zelenyzar/habit_project/
    ```
2. Создайте и активируйте виртуальное окружение:
    ```bash
    python -m venv venv
    source venv/bin/activate        # Linux/macOS
    venv\Scripts\activate           # Windows
    ```
3. Установите зависимости:
    ```bash
    pip install -r requirements.txt
    ```
4. Скопируйте файл-шаблон `.env.sample` в `.env` рядом с `manage.py` и заполните переменные окружения:
`SECRET_KEY`, `DEBUG`, данные подключения к PostgreSQL (`NAME`, `USER`, `PASSWORD`, `HOST`, `PORT`),
`TG_TOKEN`, `ALLOWED_HOSTS`.

    ```bash
    cp .env.sample .env      # Linux/macOS
    copy .env.sample .env    # Windows (CMD/PowerShell)
    ```
5. Примените миграции:
    ```bash
    python manage.py migrate
    ```
6. Создайте суперпользователя:
    ```bash
    python manage.py csu
    ```
   
### Запуск через Docker (одна команда)

Проект полностью работает в контейнерах (web, PostgreSQL, Redis, Celery worker,
celery-beat, Telegram-бот, nginx). После создания `.env` запустите:

```bash
docker compose up -d --build
```

При старте автоматически применяются миграции, поднимаются все сервисы,
сайт доступен на http://127.0.0.1/ (порт 80 через nginx).
Суперпользователя создайте командой:

```bash
docker compose exec web python manage.py createsuperuser
```

Остановить и удалить всё вместе с данными:

```bash
docker compose down -v
```

## Использование проекта:
1. Запустите Redis (брокер сообщений для Celery):
    ```bash
    redis-server
    ```
2. Запустите сервер разработки:
    ```bash
    python manage.py runserver
    ```
3. В отдельном терминале запустите Celery worker и планировщик:
    ```bash
    celery -A config worker -l info -P solo
    celery -A config beat -l info
    ```
4. Для напоминаний в Telegram запустите бота:
    ```bash
    python manage.py runbot
    ```
5. Откройте в браузере:
    - сайт: http://127.0.0.1:8000/
    - документация API: http://127.0.0.1:8000/swagger/ или http://127.0.0.1:8000/redoc/
6. Зарегистрируйтесь через `/api/users/register/`, получите токены на `/api/token/obtain/` 
и передавайте access-токен в заголовке `Authorization: Bearer <token>`.

## Модели:

### User (пользователь)
Стандартная модель Django с кастомным профилем. Используется как основа для всех привычек и напоминаний.

### UserProfile (профиль пользователя)
Связана с `User` по OneToOne. Содержит:
- `tg_chat_id` — ID чата Telegram для отправки напоминаний;
- дополнительные поля для интеграции с внешними сервисами.

### Habit (привычка)
Основная модель проекта. Ключевые поля:
- `user` — владелец привычки (ForeignKey);
- `action` — описание действия;
- `place`, `time` — место и время выполнения;
- `is_pleasant` — флаг «приятная привычка»;
- `periodicity` — периодичность (в днях, 1–7);
- `duration_minutes` — длительность (в минутах, 1–2);
- `reward` — вознаграждение;
- `related_habit` — связанная привычка (только для приятных);
- `is_public` — флаг публичности;
- валидации: запрет одновременного указания `reward` и `related_habit`, требование, чтобы связанная привычка была приятной.

## Основные эндпоинты API

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/api/users/` | список пользователей |
| POST | `/api/users/register/` | регистрация пользователя |
| POST | `/api/token/obtain/` | получение JWT-пары (access и refresh) |
| POST | `/api/token/refresh/` | обновление access-токена |
| GET/POST | `/api/habits/` | список привычек пользователя / создание привычки |
| GET/PUT/PATCH/DELETE | `/api/habits/{id}/` | просмотр, изменение и удаление привычки |
| GET | `/api/habits/public/` | список публичных привычек *(если в `HabitViewSet` объявлен экшен `public`)* |

## Запуск фоновых задач и бота

- `celery -A config worker -l info -P solo` — обработчик фоновых задач: отправка напоминаний
в Telegram по расписанию;
- `celery -A config beat -l info` — планировщик: периодически проверяет привычки и ставит задачи
на отправку;
- `python manage.py runbot` — Telegram-бот: привязывает `tg_chat_id` к профилю пользователя
и доставляет уведомления.

Для работы задач должен быть запущен Redis.

## Покрытие тестами

Покрытие кода тестами: **80%** 

## Настройка CI/CD и деплой на сервер

### 1. Подготовка сервера
На сервере (Ubuntu) установлены Docker и Docker Compose, создан пользователь
`deploy` с правами на управление Docker (добавлен в группу `docker`):

```bash
docker --version        # Docker version 29.10.2
docker compose version  # Docker Compose v5.8.1
```

Для SSH-доступа из CI на сервере сгенерирована пара ключей:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/ci_deploy -N ""
cat ~/.ssh/ci_deploy.pub >> ~/.ssh/authorized_keys
```

Приватный ключ забирается на машину разработчика и хранится только в секретах GitHub.

### 2. Секреты GitHub

В настройках репозитория (Settings → Secrets and variables → Actions) добавлены:

- `SSH_HOST` — IP-адрес сервера;
- `SSH_USER` — имя пользователя (deploy);
- `SSH_KEY` — содержимое приватного ключа целиком, включая строки
  `BEGIN/END OPENSSH PRIVATE KEY`.

### 3. Workflow

Файл `.github/workflows/main.yml` описывает три job, выполняемые последовательно:

1. **tests** — поднимает сервисы (PostgreSQL, Redis), ставит зависимости, проверяет стиль кода
(`flake8`) и запускает тесты с покрытием;
2. **build** — собирает Docker-образ и публикует его в Docker Hub;
3. **deploy** — выполняется только на пуш в `main`:

```yaml
deploy:
  runs-on: ubuntu-latest
  needs: build
  if: github.ref == 'refs/heads/main' && github.event_name == 'push'
  steps:
    - name: Deploy to server via SSH
      run: |
        mkdir -p ~/.ssh
        ssh-keyscan -H \${{ secrets.SSH_HOST }} >> ~/.ssh/known_hosts
        echo "${{ secrets.SSH_KEY }}" > ~/.ssh/ci_deploy
        chmod 600 ~/.ssh/ci_deploy
        ssh -i ~/.ssh/ci_deploy -o IdentitiesOnly=yes \
          ${{ secrets.SSH_USER }}@${{ secrets.SSH_HOST }} \
          'cd /home/deploy/drf && git pull origin main && \
           docker compose down && docker compose up -d --build && \
           docker compose exec -T web python manage.py migrate'
```

Ключевые моменты workflow:

- `ssh-keyscan` добавляет отпечаток сервера в `known_hosts` до подключения — иначе раннер
упадёт с `Host key verification failed`;
- команды скрипта связаны через `&&`: при сбое любого шага деплой завершается ошибкой,
и на сервере не остаётся полусобранного проекта;
- после обновления кода автоматически накатываются миграции.

### 4. Процесс релиза

1. Работа ведётся в ветке `habits`; правки попадают в `main` через Pull Request.
2. PR запускает прогон tests на ветке — слить можно только зелёный PR.
3. После merge в `main` конвейер tests → build → deploy выполняется автоматически,
и новая версия оказывается на сервере без ручных действий.

Проверить результат деплоя можно по адресу `http://<адрес_сервера>/admin/`.
