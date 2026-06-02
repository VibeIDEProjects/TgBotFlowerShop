"""
Заглушки для локальной разработки и демо. Реализуют те же интерфейсы,
что и боевые провайдеры, поэтому весь остальной код ведёт себя одинаково.
"""
from typing import List, Optional

from ..base import (
    CrmProvider,
    CustomerDTO,
    OrderDTO,
    ProductDTO,
    StockDTO,
    WarehouseProvider,
)

_DEMO_CATALOG = [
    ProductDTO("d1", "BQ-001", "Букет «Нежность»", 3490, 12,
               "25 пионовидных роз в фоамиране.", "Букеты",
               "https://images.unsplash.com/photo-1561181286-d3fee7d55364?w=600"),
    ProductDTO("d2", "BQ-002", "Букет «Полевой»", 2190, 20,
               "Ромашки, лаванда, зелень.", "Букеты",
               "https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=600"),
    ProductDTO("d3", "BQ-003", "101 роза", 8990, 5,
               "Классические красные розы 60 см.", "Розы",
               "https://images.unsplash.com/photo-1518895949257-7621c3c786d7?w=600"),
    ProductDTO("d4", "BX-010", "Цветы в коробке", 4290, 8,
               "Микс сезонных цветов в шляпной коробке.", "Композиции",
               "https://images.unsplash.com/photo-1487070183336-b863922373d4?w=600"),
    ProductDTO("d5", "PL-020", "Орхидея в горшке", 2790, 15,
               "Фаленопсис, 2 ветки.", "Растения",
               "https://images.unsplash.com/photo-1524598171363-29139cc4c1de?w=600"),
]


class DemoWarehouse(WarehouseProvider):
    def fetch_catalog(self) -> List[ProductDTO]:
        return list(_DEMO_CATALOG)

    def fetch_stock(self, external_ids: Optional[List[str]] = None) -> List[StockDTO]:
        return [StockDTO(p.external_id, p.stock) for p in _DEMO_CATALOG]

    def reserve_or_ship(self, order: OrderDTO) -> str:
        return f"demo-ship-{order.local_id}"


class DemoCrm(CrmProvider):
    def upsert_contact(self, customer: CustomerDTO) -> str:
        return f"demo-contact-{abs(hash(customer.phone or customer.name)) % 100000}"

    def create_lead(self, order: OrderDTO) -> str:
        return f"demo-lead-{order.local_id}"

    def update_lead_status(self, lead_id: str, status: str) -> None:
        return None
