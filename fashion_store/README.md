# Fashion Store — Telegram Mini App starter

A first working foundation for a fashion e-commerce platform: FastAPI + PostgreSQL + aiogram 3 + React/Vite.

## Current implementation

- FastAPI backend and PostgreSQL models for users, products, variants, categories, orders and order items.
- Telegram Mini App `initData` HMAC validation on protected API endpoints.
- Public product/category API.
- Admin-only product creation and publication endpoints (Telegram-authenticated admin records must be provisioned in DB).
- Order creation with server-side price calculation, PostgreSQL row locking for variant stock, and stock restoration on cancellation.
- Telegram bot `/start` with Mini App launch button and `/help`.
- Editorial-style responsive storefront, product detail/variant selection, cart and basic checkout form.
- Responsive QR-code block generated from the public Telegram bot username; the QR encodes the HTTPS Telegram Mini App deep link.
- Docker Compose for local development.

## Important status

This is the initial source-code foundation, not yet a production-ready store. The separate Web Admin, complete mobile Admin UI, cloud object-storage upload adapter, admin provisioning workflow, Alembic migrations, notification outbox worker, delivery-zone pricing, and full automated test suite still need implementation. Do not deploy it for real orders until those are completed and security-reviewed.

## Run locally

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Add your Telegram bot token to `TELEGRAM_BOT_TOKEN`, set `MINI_APP_URL` after deploying the frontend, and set `VITE_TELEGRAM_BOT_USERNAME` to the bot username without `@` (for example, `my_clothes_shop_bot`). Rebuild the frontend after changing this Vite variable.
4. In `@BotFather`, configure the bot as a Main Mini App and set its HTTPS Mini App URL. The QR uses `https://t.me/<bot_username>?startapp`, which opens the bot/Mini App entry point in Telegram.
5. Run `docker compose up --build`.
6. API docs: http://localhost:8000/docs
7. Frontend: http://localhost:5173

For local browser testing, Telegram `initData` is absent, so protected actions such as checkout/admin APIs will return 401. Test those inside a Telegram Mini App configured with an HTTPS URL.

## Run the bot separately

From `backend/` with dependencies installed and `.env` available:

```bash
python -m app.bot.main
```

The bot uses polling for local development. Production should use a verified Telegram webhook with a secret token and a process supervisor.

## Database

Development startup creates tables automatically. Production must use Alembic migrations; automatic `create_all` is disabled when `ENVIRONMENT=production`.

## Security notes

- Never commit `.env`.
- Never expose the bot token or storage secret to frontend code.
- Provision the first Super Admin through a protected one-time server-side process before enabling admin routes.
- Restrict CORS origins to the real deployed domains.
- Use managed PostgreSQL backups and object-storage versioning/backups.

## Provision the first Telegram Super Admin

After the database is running, set `ADMIN_BOOTSTRAP_TELEGRAM_ID` to the owner's numeric Telegram ID in `.env`, then run from `backend/` in an environment with the backend dependencies installed:

```bash
python -m scripts.bootstrap_admin
```

The script refuses to create another Super Admin if one already exists.
