# Tic-Tac-Toe Backend (Flask + JWT)

Backend API for an online Tic-Tac-Toe game with JWT authentication, game history, and leaderboard support.

## About this project

I built this project myself as a backend practice case: not just a set of endpoints, but a small real service with authentication, game flow, and persistent results. I focused on clean layering so the codebase stays readable and easy to extend.

## What this project does

- user registration and login
- JWT auth (`access` + `refresh` tokens)
- creating games (vs computer or vs another user)
- joining open games
- making moves with board validation
- completed games history for current user
- top players leaderboard by win ratio

## Tech stack

- Python
- Flask
- SQLAlchemy
- PostgreSQL
- `flask-jwt-extended`
- `python-dotenv`

## Project structure

- `src/main.py` - Flask app entry point
- `src/web/route/` - API routes (`auth`, `game`)
- `src/domain/` - domain models and business logic
- `src/datasource/` - database config, entities, repositories
- `src/di/` - dependency container

## API endpoints

### Auth

- `POST /auth/signup` - register
- `POST /auth/login` - get `accessToken` + `refreshToken`
- `POST /auth/refresh/access` - refresh access token
- `POST /auth/refresh/refresh` - refresh refresh token
- `GET /auth/me` - current user by bearer token
- `GET /auth/user/<uuid>` - public user info by UUID

### Game

- `POST /game` - create game
- `GET /game/available` - list joinable games
- `POST /game/<uuid>/join` - join waiting game
- `GET /game/<uuid>` - get game state
- `POST /game/<uuid>` - make move
- `GET /game/history` - completed games of current user
- `GET /game/leaderboard?top=N` - top N players

## Run locally

1. Go to source directory:
   - `cd src`
2. Create virtual environment and install dependencies:
   - `python -m venv .venv`
   - Windows: `.venv\Scripts\activate`
   - `pip install -r requirements.txt`
3. Prepare env file:
   - copy `.env.example` to `.env`
   - set `DATABASE_URL`, `SECRET_KEY`, `JWT_SECRET_KEY`
4. Run:
   - `python main.py`

Default server: `http://localhost:5000`
Swagger UI: `http://localhost:5000/docs`

## Run with Docker

- Start app + PostgreSQL:
  - `docker compose up --build`
- After startup:
  - API: `http://localhost:5000`
  - Swagger: `http://localhost:5000/docs`

## Environment variables

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - Flask secret key
- `JWT_SECRET_KEY` - JWT signing key
- `JWT_ACCESS_EXPIRES_MINUTES` - access token lifetime
- `JWT_REFRESH_EXPIRES_DAYS` - refresh token lifetime
- `HOST`, `PORT`, `DEBUG` - server settings

## Notes

- This repository contains only backend API.
- Database must be available before start.
- API is protected by bearer auth for most game routes.

## What I would improve next

- add unit and integration tests for auth/game flows
- introduce DB migrations with Alembic
- add rate limiting and better auth audit logging