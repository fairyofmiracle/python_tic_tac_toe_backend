# Инструкция: проверка API в Postman

Базовый URL (если сервер на локальной машине): **http://localhost:5000**

Во всех запросах, где указано «Bearer», в заголовок **Authorization** нужно подставить полученный ранее **accessToken**.

---

## 1. Запуск сервера

В папке `src` выполните:

```bash
python main.py
```

Убедитесь, что в консоли есть строка вида `Server running on: 0.0.0.0:5000` и список эндпоинтов. Порт может быть другой, если в `.env` задан `PORT`.

---

## 2. Регистрация и вход (JWT)

### 2.1 Регистрация — POST /auth/signup

- **Метод:** POST  
- **URL:** `http://localhost:5000/auth/signup`  
- **Headers:** `Content-Type: application/json`  
- **Body (raw, JSON):**
  ```json
  {
    "login": "myuser",
    "password": "mypassword"
  }
  ```
- **Ожидание:** статус **201** (или 409, если логин уже занят).

### 2.2 Вход (получение токенов) — POST /auth/login

- **Метод:** POST  
- **URL:** `http://localhost:5000/auth/login`  
- **Headers:** `Content-Type: application/json`  
- **Body (raw, JSON):**
  ```json
  {
    "login": "myuser",
    "password": "mypassword"
  }
  ```
- **Ожидание:** статус **200**, в теле что‑то вроде:
  ```json
  {
    "type": "Bearer",
    "accessToken": "eyJhbGc...",
    "refreshToken": "eyJhbGc..."
  }
  ```
- **Дальше:** скопируйте значение **accessToken** — оно нужно для всех защищённых запросов ниже.

### 2.3 Обновление access-токена — POST /auth/refresh/access

- **Метод:** POST  
- **URL:** `http://localhost:5000/auth/refresh/access`  
- **Headers:** `Content-Type: application/json`  
- **Body (raw, JSON):**
  ```json
  {
    "refreshToken": "сюда_вставить_refreshToken_из_логина"
  }
  ```
- **Ожидание:** статус **200**, новая пара **accessToken** и **refreshToken**. Авторизация не нужна.

### 2.4 Текущий пользователь — GET /auth/me

- **Метод:** GET  
- **URL:** `http://localhost:5000/auth/me`  
- **Headers:**  
  - `Authorization: Bearer <ваш_accessToken>`
- **Ожидание:** статус **200**, в теле `uuid` и `login` текущего пользователя.

---

## 3. Игры

Во всех запросах ниже нужен заголовок **Authorization: Bearer &lt;accessToken&gt;** (подставьте свой accessToken).

### 3.1 Создать игру — POST /game

- **Метод:** POST  
- **URL:** `http://localhost:5000/game`  
- **Headers:** `Content-Type: application/json`, `Authorization: Bearer <accessToken>`  
- **Body (raw, JSON):**
  - с компьютером: `{"vs_computer": true}`  
  - с игроком: `{"vs_computer": false}`  
- **Ожидание:** статус **201**, в теле есть **uuid** игры.

### 3.2 Список доступных игр — GET /game/available

- **Метод:** GET  
- **URL:** `http://localhost:5000/game/available`  
- **Headers:** `Authorization: Bearer <accessToken>`  
- **Ожидание:** статус **200**, в теле массив **games**.

### 3.3 История завершённых игр — GET /game/history

- **Метод:** GET  
- **URL:** `http://localhost:5000/game/history`  
- **Headers:** `Authorization: Bearer <accessToken>`  
- **Ожидание:** статус **200**, в теле массив **games** (завершённые игры текущего пользователя).

### 3.4 Таблица лидеров — GET /game/leaderboard

- **Метод:** GET  
- **URL:** `http://localhost:5000/game/leaderboard?top=10`  
- **Headers:** `Authorization: Bearer <accessToken>`  
- Параметр **top** — сколько игроков вернуть (по умолчанию 10).  
- **Ожидание:** статус **200**, в теле массив **players** с полями **uuid**, **login**, **win_ratio**.

### 3.5 Присоединиться к игре — POST /game/&lt;uuid&gt;/join

- **Метод:** POST  
- **URL:** `http://localhost:5000/game/<uuid_игры>/join`  
- **Headers:** `Authorization: Bearer <accessToken>` (второй игрок).  
- **Ожидание:** статус **200**.

### 3.6 Получить игру — GET /game/&lt;uuid&gt;

- **Метод:** GET  
- **URL:** `http://localhost:5000/game/<uuid_игры>`  
- **Headers:** `Authorization: Bearer <accessToken>`  
- **Ожидание:** статус **200**, в теле данные игры (board, state и т.д.).

### 3.7 Сделать ход — POST /game/&lt;uuid&gt;

- **Метод:** POST  
- **URL:** `http://localhost:5000/game/<uuid_игры>`  
- **Headers:** `Content-Type: application/json`, `Authorization: Bearer <accessToken>`  
- **Body (raw, JSON):** поле **board** — матрица 3×3 (0 — пусто, 1 — X, 2 — O), например:
  ```json
  {
    "board": [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
  }
  ```
- **Ожидание:** статус **200**.

---

## 4. Как подставлять Bearer в Postman

1. После **POST /auth/login** скопируйте значение **accessToken** из ответа.  
2. В запросе откройте вкладку **Headers**.  
3. Добавьте заголовок:  
   - **Key:** `Authorization`  
   - **Value:** `Bearer <вставьте_сюда_accessToken>` (слово `Bearer` и пробел обязательны).  

Либо вкладка **Authorization** → тип **Bearer Token** → в поле Token вставить только сам токен (без слова Bearer).

---

## 5. Проверка тестами из кода

В папке `src` при **уже запущенном** сервере выполните:

```bash
python test_api.py
```

Нажмите Enter по запросу. Скрипт по очереди проверит: регистрацию, вход (JWT), /auth/me, /auth/user, создание игр, /game/available, join, получение игры, ход, **/game/history**, **/game/leaderboard**. Все шаги должны завершиться с [OK].

---

## 6. Типичные ошибки

| Ситуация | Что проверить |
|----------|----------------|
| 401 Unauthorized | Есть ли заголовок `Authorization: Bearer <token>` и не истёк ли accessToken (логин заново или refresh). |
| 500 при запросах к БД | Запущена ли PostgreSQL, верный ли `DATABASE_URL` в `.env`. |
| Connection refused | Запущен ли сервер (`python main.py`) и совпадает ли порт с тем, что в Postman. |
