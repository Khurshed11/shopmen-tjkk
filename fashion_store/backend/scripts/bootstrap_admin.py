"""One-time bootstrap for the first Telegram Super Admin.
Run from backend/: python -m scripts.bootstrap_admin
"""
import asyncio
from sqlalchemy import select
from app.core.config import settings
from app.database.session import SessionLocal
from app.models import AdminAccount

async def main():
    telegram_id = settings.admin_bootstrap_telegram_id
    if not telegram_id:
        raise SystemExit("Set ADMIN_BOOTSTRAP_TELEGRAM_ID in .env first")
    async with SessionLocal() as db:
        existing = (await db.execute(select(AdminAccount).where(AdminAccount.role == "SUPER_ADMIN"))).scalar_one_or_none()
        if existing:
            raise SystemExit("A Super Admin already exists; refusing to create another")
        db.add(AdminAccount(telegram_id=telegram_id, role="SUPER_ADMIN", is_active=True))
        await db.commit()
    print(f"Super Admin provisioned for Telegram ID {telegram_id}")

if __name__ == "__main__":
    asyncio.run(main())
