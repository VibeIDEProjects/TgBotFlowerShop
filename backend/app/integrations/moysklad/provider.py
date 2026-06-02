"""
Адаптер МойСклад → интерфейс WarehouseProvider.

ВАЖНО для приёмки: эндпоинты и поля ниже соответствуют JSON API 1.2, но точные
названия складов/организаций/полей нужно сверить с конкретным аккаунтом
(особенно meta-ссылки на organization/store при создании отгрузки).
Помечено TODO там, где требуется аккаунт-специфичная настройка.
"""
from typing import List, Optional

import httpx

from ..base import (
    IntegrationError,
    OrderDTO,
    ProductDTO,
    StockDTO,
    WarehouseProvider,
)
from .client import MoySkladClient


def _price_to_rub(value: int) -> float:
    # МойСклад хранит цены в копейках.
    return round((value or 0) / 100, 2)


class MoySkladProvider(WarehouseProvider):
    def __init__(self) -> None:
        self.client = MoySkladClient()

    def fetch_catalog(self) -> List[ProductDTO]:
        try:
            data = self.client.get("/entity/product", params={"limit": 1000})
        except httpx.HTTPError as e:
            raise IntegrationError(f"МойСклад fetch_catalog: {e}") from e

        products: List[ProductDTO] = []
        for row in data.get("rows", []):
            sale_prices = row.get("salePrices") or []
            price = _price_to_rub(sale_prices[0]["value"]) if sale_prices else 0.0
            products.append(
                ProductDTO(
                    external_id=row["id"],
                    sku=row.get("code", "") or row.get("article", ""),
                    title=row.get("name", ""),
                    price=price,
                    stock=0,  # остаток приходит отдельным отчётом, см. fetch_stock
                    description=row.get("description", ""),
                    category=(row.get("pathName") or "").split("/")[-1],
                    image_url="",  # картинки тянутся отдельно (entity/product/{id}/images)
                    is_active=not row.get("archived", False),
                )
            )
        return products

    def fetch_stock(self, external_ids: Optional[List[str]] = None) -> List[StockDTO]:
        try:
            # Отчёт по остаткам: report/stock/all
            data = self.client.get("/report/stock/all", params={"limit": 1000})
        except httpx.HTTPError as e:
            raise IntegrationError(f"МойСклад fetch_stock: {e}") from e

        result: List[StockDTO] = []
        for row in data.get("rows", []):
            meta_href = row.get("meta", {}).get("href", "")
            ext_id = meta_href.rstrip("/").split("/")[-1] if meta_href else ""
            stock = int(row.get("stock", 0) or 0)
            if ext_id:
                result.append(StockDTO(ext_id, max(stock, 0)))
        return result

    def reserve_or_ship(self, order: OrderDTO) -> str:
        # TODO(аккаунт): подставить meta организации и склада из настроек аккаунта.
        # Здесь — каркас создания отгрузки (demand). На реальном аккаунте нужны
        # ссылки organization и store, иначе МойСклад вернёт ошибку валидации.
        raise IntegrationError(
            "reserve_or_ship: требуется настройка meta организации/склада МойСклад "
            "(см. TODO в moysklad/provider.py)"
        )
