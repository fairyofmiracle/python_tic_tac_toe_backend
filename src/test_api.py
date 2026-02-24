"""
Тесты API — всё то же, что в инструкции для Postman.
Запуск: сервер должен работать (python main.py). Затем: python test_api.py
"""

import requests
import json
import uuid as uuid_module

BASE_URL = "http://localhost:5000"
TIMEOUT = 10

# Уникальные логины для этого прогона (чтобы не конфликтовать с существующими)
RUN_ID = uuid_module.uuid4().hex[:8]
USER1_LOGIN = f"testuser_{RUN_ID}"
USER1_PASS = "testpass123"
USER2_LOGIN = f"testuser2_{RUN_ID}"
USER2_PASS = "testpass456"


def bearer_headers(access_token: str) -> dict:
    """Заголовок Authorization: Bearer <accessToken> для JWT."""
    return {"Authorization": f"Bearer {access_token}"}


def print_step(step_num: int, description: str):
    print(f"\n{'='*70}")
    print(f"  STEP {step_num}: {description}")
    print('='*70)


def print_response(response: requests.Response):
    print(f"  Status: {response.status_code}")
    try:
        print(f"  Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception:
        print(f"  Body: {response.text[:500]}")


# --- Регистрация (как в Postman: POST /auth/signup) ---
def test_signup(login: str, password: str) -> bool:
    print_step(1, "POST /auth/signup — Регистрация")
    try:
        response = requests.post(
            f"{BASE_URL}/auth/signup",
            json={"login": login, "password": password},
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code in (201, 409)  # 201 created, 409 already exists
        if ok:
            print("  [OK]")
        return ok
    except requests.exceptions.ConnectionError:
        print("  ERROR: Сервер не запущен. Запустите: python main.py")
        return False
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Вход (POST /auth/login, тело JSON) → accessToken, затем GET /auth/me для uuid ---
def test_login(login: str, password: str) -> tuple[dict | None, str | None]:
    print_step(2, "POST /auth/login — Вход (JWT: login, password → accessToken, refreshToken)")
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"login": login, "password": password},
            timeout=TIMEOUT,
        )
        print_response(response)
        if response.status_code != 200:
            return None, None
        data = response.json()
        access_token = data.get("accessToken")
        if not access_token:
            print("  ERROR: В ответе нет accessToken")
            return None, None
        headers = bearer_headers(access_token)
        # UUID текущего пользователя — по accessToken через GET /auth/me
        me = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=TIMEOUT)
        if me.status_code != 200:
            print("  ERROR: GET /auth/me не удался")
            return None, None
        user_uuid = me.json().get("uuid")
        if user_uuid:
            print(f"  [OK] User UUID: {user_uuid}")
        return headers, user_uuid
    except Exception as e:
        print(f"  ERROR: {e}")
        return None, None


# --- Информация о пользователе по UUID (GET /auth/user/<uuid>) ---
def _json(response: requests.Response) -> dict:
    try:
        return response.json() or {}
    except Exception:
        return {}


def test_get_user(headers: dict, user_uuid: str) -> bool:
    print_step(3, "GET /auth/user/<uuid> — Информация о пользователе")
    try:
        response = requests.get(
            f"{BASE_URL}/auth/user/{user_uuid}",
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code == 200 and "login" in _json(response)
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Создание игры с компьютером (POST /game, vs_computer: true) ---
def test_create_game_vs_computer(headers: dict) -> str | None:
    print_step(4, "POST /game — Создание игры с компьютером (vs_computer: true)")
    try:
        response = requests.post(
            f"{BASE_URL}/game",
            json={"vs_computer": True},
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        if response.status_code != 201:
            return None
        game_uuid = response.json().get("uuid")
        if game_uuid:
            print(f"  [OK] Game UUID: {game_uuid}")
        return game_uuid
    except Exception as e:
        print(f"  ERROR: {e}")
        return None


# --- Создание игры с игроком (POST /game, vs_computer: false) ---
def test_create_game_vs_user(headers: dict) -> str | None:
    print_step(5, "POST /game — Создание игры с игроком (vs_computer: false)")
    try:
        response = requests.post(
            f"{BASE_URL}/game",
            json={"vs_computer": False},
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        if response.status_code != 201:
            return None
        game_uuid = response.json().get("uuid")
        if game_uuid:
            print(f"  [OK] Game UUID: {game_uuid}")
        return game_uuid
    except Exception as e:
        print(f"  ERROR: {e}")
        return None


# --- Список доступных игр (GET /game/available) ---
def test_get_available_games(headers: dict) -> bool:
    print_step(6, "GET /game/available — Доступные игры (ожидающие второго игрока)")
    try:
        response = requests.get(
            f"{BASE_URL}/game/available",
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code == 200 and "games" in _json(response)
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Присоединиться к игре (POST /game/<uuid>/join) — от имени второго игрока ---
def test_join_game(headers_second_player: dict, game_uuid: str) -> bool:
    print_step(7, "POST /game/<uuid>/join — Второй игрок присоединяется к игре")
    try:
        response = requests.post(
            f"{BASE_URL}/game/{game_uuid}/join",
            headers=headers_second_player,
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code == 200
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Получить текущую игру (GET /game/<uuid>) ---
def test_get_game(headers: dict, game_uuid: str) -> bool:
    print_step(8, "GET /game/<uuid> — Получить текущую игру")
    try:
        response = requests.get(
            f"{BASE_URL}/game/{game_uuid}",
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        if response.status_code != 200:
            return False
        data = response.json()
        ok = "board" in data or "uuid" in data
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Сделать ход (POST /game/<uuid>, body: {"board": [[0,0,0],[0,0,0],[0,0,0]]}) ---
def test_make_move(headers: dict, game_uuid: str, board: list) -> bool:
    print_step(9, "POST /game/<uuid> — Сделать ход (board 3x3: 0=пусто, 1=X, 2=O)")
    try:
        response = requests.post(
            f"{BASE_URL}/game/{game_uuid}",
            json={"board": board},
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code == 200
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- История завершённых игр (GET /game/history) ---
def test_game_history(headers: dict) -> bool:
    print_step(10, "GET /game/history — Завершённые игры пользователя")
    try:
        response = requests.get(f"{BASE_URL}/game/history", headers=headers, timeout=TIMEOUT)
        print_response(response)
        ok = response.status_code == 200 and "games" in _json(response)
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


# --- Таблица лидеров (GET /game/leaderboard?top=N) ---
def test_leaderboard(headers: dict, top: int = 5) -> bool:
    print_step(11, f"GET /game/leaderboard?top={top} — Топ игроков по соотношению побед")
    try:
        response = requests.get(
            f"{BASE_URL}/game/leaderboard",
            params={"top": top},
            headers=headers,
            timeout=TIMEOUT,
        )
        print_response(response)
        ok = response.status_code == 200 and "players" in _json(response)
        if ok:
            print("  [OK]")
        return ok
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


def main():
    print("\n" + "="*70)
    print("  API TESTS — все сценарии из инструкции Postman")
    print("="*70)
    print(f"\n  BASE_URL: {BASE_URL}")
    print(f"  Уникальный прогон: {RUN_ID} (логины: {USER1_LOGIN}, {USER2_LOGIN})")
    print("\n  Убедитесь, что сервер запущен: python main.py")
    print("  Нажмите Enter для запуска тестов...")
    input()

    # --- Игрок 1: регистрация и вход ---
    if not test_signup(USER1_LOGIN, USER1_PASS):
        print("\n[FAIL] Регистрация игрока 1 не прошла.")
        return
    headers1, user1_uuid = test_login(USER1_LOGIN, USER1_PASS)
    if not headers1 or not user1_uuid:
        print("\n[FAIL] Вход игрока 1 не прошёл.")
        return

    # --- GET /auth/user/<uuid> ---
    test_get_user(headers1, user1_uuid)

    # --- Игра с компьютером: создать, получить, ход ---
    game_vs_cpu = test_create_game_vs_computer(headers1)
    if game_vs_cpu:
        test_get_game(headers1, game_vs_cpu)
        # Первый ход крестика (1) в левый верхний угол
        test_make_move(
            headers1,
            game_vs_cpu,
            [[1, 0, 0], [0, 0, 0], [0, 0, 0]],
        )

    # --- Игра с игроком: игрок 1 создаёт игру ---
    game_vs_user = test_create_game_vs_user(headers1)
    if not game_vs_user:
        print("\n[SKIP] Создание игры с игроком не удалось, пропуск join.")
    else:
        # Список доступных игр (должна быть наша)
        test_get_available_games(headers1)

        # --- Игрок 2: регистрация, вход, присоединение ---
        if not test_signup(USER2_LOGIN, USER2_PASS):
            print("\n[SKIP] Регистрация игрока 2 не прошла, пропуск join.")
        else:
            headers2, _ = test_login(USER2_LOGIN, USER2_PASS)
            if headers2:
                test_join_game(headers2, game_vs_user)
                test_get_game(headers2, game_vs_user)

    # --- История игр и таблица лидеров (новые эндпоинты T05) ---
    test_game_history(headers1)
    test_leaderboard(headers1, top=5)

    print("\n" + "="*70)
    print("  ТЕСТЫ ЗАВЕРШЕНЫ")
    print("="*70)



if __name__ == "__main__":
    main()
