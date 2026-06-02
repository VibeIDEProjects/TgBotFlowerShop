"""
Заглушка оплаты для разработки: сразу отдаёт «успех», чтобы можно было
прогнать весь сценарий заказа без ключей ЮKassa.
"""
import uuid

from ..base import OrderDTO, PaymentProvider, PaymentResult


class FakePaymentProvider(PaymentProvider):
    def create_payment(self, order: OrderDTO, return_url: str = "") -> PaymentResult:
        pid = f"fake-{uuid.uuid4().hex[:12]}"
        # confirmation_url ведёт на наш же эндпоинт, который имитирует успешную оплату.
        return PaymentResult(
            payment_id=pid,
            confirmation_url=f"/api/payments/fake-confirm?payment_id={pid}",
            status="pending",
        )

    def parse_webhook(self, body: dict) -> tuple[str, str]:
        return body.get("payment_id", ""), body.get("status", "succeeded")
