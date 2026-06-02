from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Telegram
    telegram_bot_token: str = "123456:CHANGE_ME"

    # DB
    database_url: str = "sqlite:///./flowershop.db"

    # Providers
    warehouse_provider: str = "demo"   # demo | moysklad
    crm_provider: str = "demo"         # demo | amocrm

    # МойСклад
    moysklad_token: str = ""
    moysklad_login: str = ""
    moysklad_password: str = ""

    # amoCRM
    amocrm_base_url: str = ""
    amocrm_access_token: str = ""
    amocrm_pipeline_id: str = ""
    amocrm_status_id: str = ""

    # ЮKassa
    yookassa_shop_id: str = ""
    yookassa_secret_key: str = ""
    yookassa_return_url: str = ""

    # CORS
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
