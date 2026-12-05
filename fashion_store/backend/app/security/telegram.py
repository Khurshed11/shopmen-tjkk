import hashlib, hmac, json, time
from urllib.parse import parse_qsl
from fastapi import HTTPException
from app.core.config import settings

def validate_telegram_init_data(init_data: str) -> dict:
    if not settings.telegram_bot_token:
        raise HTTPException(status_code=503, detail="Telegram authentication is not configured")
    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = pairs.pop("hash", None)
        if not received_hash:
            raise ValueError("Missing hash")
        auth_date = int(pairs.get("auth_date", "0"))
        if abs(int(time.time()) - auth_date) > settings.telegram_init_data_max_age:
            raise ValueError("Expired initData")
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret_key = hmac.new(b"WebAppData", settings.telegram_bot_token.encode(), hashlib.sha256).digest()
        calculated = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calculated, received_hash):
            raise ValueError("Invalid signature")
        user = json.loads(pairs["user"])
        if not user.get("id"):
            raise ValueError("Missing Telegram user")
        return user
    except (ValueError, KeyError, json.JSONDecodeError):
        raise HTTPException(status_code=401, detail="Invalid or expired Telegram authorization")
