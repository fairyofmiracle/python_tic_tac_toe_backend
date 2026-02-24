"""Simple example of API usage (JWT: Bearer token)."""

import requests

BASE_URL = "http://localhost:5000"

# 1. Signup
print("1. Signing up...")
response = requests.post(
    f"{BASE_URL}/auth/signup",
    json={"login": "testuser", "password": "testpass"}
)
print(f"   Status: {response.status_code}")
print(f"   Response: {response.json()}")

# 2. Login (body JSON) → accessToken, refreshToken
print("\n2. Logging in (JWT)...")
login = "testuser"
password = "testpass"
response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"login": login, "password": password}
)
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    access_token = data["accessToken"]
    print(f"   accessToken: {access_token[:30]}...")
    headers = {"Authorization": f"Bearer {access_token}"}
else:
    print(f"   Error: {response.json()}")
    exit(1)

# 3. Create game
print("\n3. Creating game...")
response = requests.post(
    f"{BASE_URL}/game",
    json={"vs_computer": True},
    headers=headers
)
print(f"   Status: {response.status_code}")
if response.status_code == 201:
    game_data = response.json()
    game_uuid = game_data["uuid"]
    print(f"   Game UUID: {game_uuid}")
    print(f"   Board: {game_data['board']}")
else:
    print(f"   Error: {response.json()}")
    exit(1)

# 4. Get game (Bearer auth)
print("\n4. Getting game...")
response = requests.get(f"{BASE_URL}/game/{game_uuid}", headers=headers)
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    print(f"   Game: {response.json()}")
else:
    print(f"   Error: {response.json()}")
