"""
Контракты интеграций. Весь магазин работает ТОЛЬКО через эти интерфейсы,
а не напрямую с МойСклад/amoCRM/ЮKassa. Чтобы подключить другую CRM или склад,
достаточно написать новый класс-реализацию и зарегистрировать его в registry.py —
остальной код менять не нужно.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional


# ---------- DTO (нейтральные структуры обмена) ----------
@dataclass
class ProductDTO:
    external_id: str
    sku: str
    title: str
    price: float
    stock: int
    description: str = ""
    category: str = ""
    image_url: str = ""
    is_active: bool = True


@dataclass
class StockDTO:
    external_id: str
    stock: int


@dataclass
class OrderLineDTO:
    external_id: str        # id товара в складе/CRM
    title: str
    price: float
    quantity: int


@dataclass
class CustomerDTO:
    name: str
    phone: str = ""
    telegram_username: str = ""
    crm_contact_id: str = ""


@dataclass
class OrderDTO:
    local_id: int
    total: float
    lines: List[OrderLineDTO]
    customer: CustomerDTO
    delivery_address: str = ""
    comment: str = ""
    paid: bool = False


# ---------- Склад ----------
class WarehouseProvider(ABC):
    """Источник истины по каталогу, ценам и остаткам."""

    @abstractmethod
    def fetch_catalog(self) -> List[ProductDTO]:
        ...

    @abstractmethod
    def fetch_stock(self, external_ids: Optional[List[str]] = None) -> List[StockDTO]:
        ...

    @abstractmethod
    def reserve_or_ship(self, order: OrderDTO) -> str:
        """Создаёт отгрузку/резерв на складе. Возвращает внешний id документа."""
        ...


# ---------- CRM ----------
class CrmProvider(ABC):
    """Учёт клиентов и сделок."""

    @abstractmethod
    def upsert_contact(self, customer: CustomerDTO) -> str:
        """Создаёт/находит контакт. Возвращает crm_contact_id."""
        ...

    @abstractmethod
    def create_lead(self, order: OrderDTO) -> str:
        """Создаёт сделку по заказу. Возвращает crm_lead_id."""
        ...

    @abstractmethod
    def update_lead_status(self, lead_id: str, status: str) -> None:
        ...


# ---------- Оплата ----------
@dataclass
class PaymentResult:
    payment_id: str
    confirmation_url: str
    status: str


class PaymentProvider(ABC):
    @abstractmethod
    def create_payment(self, order: OrderDTO, return_url: str) -> PaymentResult:
        ...

    @abstractmethod
    def parse_webhook(self, body: dict) -> tuple[str, str]:
        """Возвращает (payment_id, status) из вебхука платёжки."""
        ...


# Исключение интеграционного слоя — чтобы api отделял ошибки внешних систем.
class IntegrationError(Exception):
    pass
