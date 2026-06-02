"""
Точка, где имя провайдера из .env превращается в конкретный объект.
Добавили новую CRM? Импортируйте класс и допишите ветку в _build_crm().
Остальной код по-прежнему работает с интерфейсами CrmProvider/WarehouseProvider.
"""
from functools import lru_cache

from ..config import get_settings
from .base import CrmProvider, PaymentProvider, WarehouseProvider

settings = get_settings()


@lru_cache
def get_warehouse() -> WarehouseProvider:
    name = settings.warehouse_provider.lower()
    if name == "moysklad":
        from .moysklad.provider import MoySkladProvider
        return MoySkladProvider()
    if name == "demo":
        from .demo.provider import DemoWarehouse
        return DemoWarehouse()
    raise ValueError(f"Unknown WAREHOUSE_PROVIDER: {name}")


@lru_cache
def get_crm() -> CrmProvider:
    name = settings.crm_provider.lower()
    if name == "amocrm":
        from .amocrm.provider import AmoCrmProvider
        return AmoCrmProvider()
    if name == "demo":
        from .demo.provider import DemoCrm
        return DemoCrm()
    raise ValueError(f"Unknown CRM_PROVIDER: {name}")


@lru_cache
def get_payment() -> PaymentProvider:
    # Пока одна платёжка; вынесена в фабрику по той же логике.
    if settings.yookassa_shop_id and settings.yookassa_secret_key:
        from .payments.yookassa import YooKassaProvider
        return YooKassaProvider()
    from .payments.fake import FakePaymentProvider
    return FakePaymentProvider()
