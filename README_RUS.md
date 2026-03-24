# Backend для игры "Крестики-нолики"

Небольшой, но полноценный API-проект на Flask: регистрация, авторизация через JWT, игры с ботом или другим пользователем, история завершенных партий и таблица лидеров.

## Что реализовано

- регистрация и вход пользователя
- JWT-авторизация (`accessToken` + `refreshToken`)
- создание игры (против компьютера или второго игрока)
- присоединение к открытым играм
- валидация хода и обновление состояния доски
- получение своей истории завершенных игр
- рейтинг игроков по соотношению побед

## Стек

- Python
- Flask
- SQLAlchemy
- PostgreSQL
- `flask-jwt-extended`
- `python-dotenv`

## Структура проекта

- `src/main.py` - точка входа
- `src/web/route/` - HTTP-роуты (`auth`, `game`)
- `src/domain/` - бизнес-логика и модели домена
- `src/datasource/` - работа с БД, сущности и репозитории
- `src/di/` - контейнер зависимостей

## Основные endpoint'ы

### Авторизация

- `POST /auth/signup` - регистрация
- `POST /auth/login` - получение пары токенов
- `POST /auth/refresh/access` - обновить access-токен
- `POST /auth/refresh/refresh` - обновить refresh-токен
- `GET /auth/me` - текущий пользователь по Bearer token
- `GET /auth/user/<uuid>` - публичная информация о пользователе

### Игра

- `POST /game` - создать игру
- `GET /game/available` - список доступных игр
- `POST /game/<uuid>/join` - присоединиться к игре
- `GET /game/<uuid>` - получить состояние игры
- `POST /game/<uuid>` - сделать ход
- `GET /game/history` - завершенные игры текущего пользователя
- `GET /game/leaderboard?top=N` - топ N игроков

## Как запустить локально

1. Перейти в директорию `src`:
   - `cd src`
2. Создать виртуальное окружение и установить зависимости:
   - `python -m venv .venv`
   - Windows: `.venv\Scripts\activate`
   - `pip install -r requirements.txt`
3. Подготовить переменные окружения:
   - скопировать `.env.example` в `.env`
   - заполнить `DATABASE_URL`, `SECRET_KEY`, `JWT_SECRET_KEY`
4. Запустить приложение:
   - `python main.py`

Сервер по умолчанию: `http://localhost:5000`
Swagger UI: `http://localhost:5000/docs`

## Запуск в Docker

- Запуск приложения + PostgreSQL:
  - `docker compose up --build`
- После запуска:
  - API: `http://localhost:5000`
  - Swagger: `http://localhost:5000/docs`

## Переменные окружения

- `DATABASE_URL` - строка подключения к PostgreSQL
- `SECRET_KEY` - ключ Flask
- `JWT_SECRET_KEY` - ключ подписи JWT
- `JWT_ACCESS_EXPIRES_MINUTES` - время жизни access-токена
- `JWT_REFRESH_EXPIRES_DAYS` - время жизни refresh-токена
- `HOST`, `PORT`, `DEBUG` - настройки запуска сервера

## Что бы улучшила дальше

- добавить тесты (unit + integration) на auth и game-логику
- вынести миграции схемы БД через Alembic
- добавить rate limiting и базовый audit/logging для auth-эндпоинтов
