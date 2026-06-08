# ⚽ ЧМ-2026 — Сайт прогнозов

MVP турнира прогнозов на Чемпионат мира 2026.

## Быстрый старт (Docker)

```bash
# 1. Скопируйте .env
cp backend/.env.example backend/.env
# Заполните API ключи в backend/.env

# 2. Поднять всё
docker compose up -d

# 3. Запустить миграции
docker compose exec api alembic upgrade head

# 4. Создать суперадмина + турнир
TOURNAMENT_PASSWORD=ваш_пароль docker compose exec api python scripts/seed.py

# 5. Фронтенд (требует Node.js 18+)
cd frontend
npm install
npm run dev
```

## Стек

| Часть       | Технология                              |
|-------------|----------------------------------------|
| Backend     | FastAPI + SQLAlchemy async + PostgreSQL |
| Cache       | Redis                                   |
| Auth        | VK ID / Telegram Widget / Yandex OAuth |
| Frontend    | React 18 + TypeScript + Vite + Tailwind |
| Deploy      | Railway.app                            |

## Переменные окружения

Смотрите `backend/.env.example` и `frontend/.env.example`.

## Деплой на Railway

1. Создайте проект на [railway.app](https://railway.app)
2. Добавьте Postgres и Redis плагины
3. Подключите git репозиторий
4. Установите переменные из `.env.example`
5. `railway up`
6. Запустите seed: `railway run python scripts/seed.py`
