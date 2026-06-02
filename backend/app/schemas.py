from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


# ---------- Каталог ----------
class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sku: str
    title: str
    description: str
    category: str
    image_url: str
    price: float
    stock: int
    is_active: bool


# ---------- Корзина ----------
class CartItemIn(BaseModel):
    product_id: int
    quantity: int = 1


class CartItemOut(BaseModel):
    product_id: int
    title: str
    price: float
    image_url: str
    quantity: int
    line_total: float


class CartOut(BaseModel):
    items: List[CartItemOut]
    total: float


# ---------- Профиль ----------
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    telegram_id: int
    first_name: str
    last_name: str
    username: str
    phone: str


class AddressIn(BaseModel):
    label: str = ""
    recipient: str = ""
    phone: str = ""
    text: str = ""


class AddressOut(AddressIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Заказы ----------
class CheckoutIn(BaseModel):
    recipient: str
    phone: str
    address: str
    comment: str = ""


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    price: float
    quantity: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    total: float
    recipient: str
    phone: str
    address: str
    comment: str
    created_at: datetime
    items: List[OrderItemOut]


class CheckoutResult(BaseModel):
    order: OrderOut
    payment_url: Optional[str] = None     # ссылка на оплату ЮKassa
    payment_id: Optional[str] = None
