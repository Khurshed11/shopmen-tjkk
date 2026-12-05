from fastapi import Header, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.models import AdminAccount
from app.security.telegram import validate_telegram_init_data

async def current_telegram_user(x_telegram_init_data: str = Header(default="")):
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="Telegram authorization required")
    return validate_telegram_init_data(x_telegram_init_data)

async def current_admin(user=Depends(current_telegram_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AdminAccount).where(AdminAccount.telegram_id == int(user["id"]), AdminAccount.is_active.is_(True)))
    admin = result.scalar_one_or_none()
    if not admin:
        raise HTTPException(status_code=403, detail="Administrator access required")
    return admin

def require_roles(*roles):
    async def dependency(admin: AdminAccount = Depends(current_admin)):
        if admin.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return admin
    return dependency
