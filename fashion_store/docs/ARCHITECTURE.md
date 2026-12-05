# Architecture decisions

- Modular monolith: one FastAPI backend with domain modules, easier to operate than premature microservices.
- PostgreSQL is the source of truth for users, catalog, variants, stock, carts and orders.
- Object storage is the source of truth for uploaded product media; the database stores object URLs and metadata.
- Telegram Mini App authentication is verified server-side using the bot token and the official Web App HMAC procedure.
- Web Admin must use a separate secure session-based authentication flow; it is planned but not implemented in this starter.
- Order totals are recalculated on the server. Variant rows are locked during stock deduction to reduce overselling.
- Payment is intentionally not integrated; orders start with `UNPAID`.
