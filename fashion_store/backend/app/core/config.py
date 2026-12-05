from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "Fashion Store API"
    environment: str = "development"
    database_url: str = "postgresql+asyncpg://fashion:fashion@localhost:5432/fashion"
    telegram_bot_token: str = ""
    telegram_webhook_secret: str = ""
    telegram_init_data_max_age: int = 3600
    cors_origins: str = "http://localhost:5173"
    admin_bootstrap_telegram_id: int = 0
    storage_endpoint: str = ""
    storage_bucket: str = "products"
    storage_access_key: str = ""
    storage_secret_key: str = ""
    web_admin_session_secret: str = "CHANGE_ME_WITH_A_LONG_RANDOM_SECRET"

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
