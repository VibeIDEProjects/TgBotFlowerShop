"""
Адаптер ЮKassa → интерфейс PaymentProvider.
Создаёт платёж и отдаёт ссылку confirmation_url для редиректа из Mini App.
Документация: https://yookassa.ru/developers/api
"""
import uuid

import httpx

from ...config import get_settings
from ..base import IntegrationError, OrderDTO, PaymentProvider, PaymentResult

API = "https://api.yookassa.ru/v3"


class YooKassaProvider(PaymentProvider):
    def __init__(self) -> None:
        s = get_settings()
        self.shop_id = s.yookassa_shop_id
        self.secret_key = s.yookassa_secret_key
        self.return_url = s.yookassa_return_url

    def create_payment(self, order: OrderDTO, return_url: str = "") -> PaymentResult:
        payload = {
            "amount": {"value": f"{order.total:.2f}", "currency": "RUB"},
            "capture": True,
            "confirmation": {
                "type": "redirect",
                "return_url": return_url or self.return_url,
            },
            "description": f"Заказ #{order.local_id}",
            "metadata": {"order_id": str(order.local_id)},
            # Чек по 54-ФЗ (упрощённо). Поля зависят от налоговой схемы магазина.
            "receipt": {
                "customer": {"phone": order.customer.phone or ""},
                "items": [
                    {
                        "description": ln.title[:128],
                        "quantity": str(ln.quantity),
                        "amount": {"value": f"{ln.price:.2f}", "currency": "RUB"},
                        "vat_code": 1,  # TODO: уточнить ставку НДС магазина
                    }
                    for ln in order.lines
                ],
            },
        }
        try:
            r = httpx.post(
                f"{API}/payments",
                json=payload,
                auth=(self.shop_id, self.secret_key),
                headers={"Idempotence-Key": str(uuid.uuid4())},
                timeout=30.0,
            )
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPError as e:
            raise IntegrationError(f"ЮKassa create_payment: {e}") from e

        return PaymentResult(
            payment_id=data["id"],
            confirmation_url=data.get("confirmation", {}).get("confirmation_url", ""),
            status=data.get("status", "pending"),
        )

    def parse_webhook(self, body: dict) -> tuple[str, str]:
        obj = body.get("object", {})
        return obj.get("id", ""), obj.get("status", "")
