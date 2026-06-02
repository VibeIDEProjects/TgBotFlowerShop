"""
Адаптер amoCRM → интерфейс CrmProvider.
Создаёт контакт и сделку (lead) по заказу из Mini App.
"""
from typing import Optional

import httpx

from ...config import get_settings
from ..base import CrmProvider, CustomerDTO, IntegrationError, OrderDTO
from .client import AmoCrmClient


class AmoCrmProvider(CrmProvider):
    def __init__(self) -> None:
        self.client = AmoCrmClient()
        s = get_settings()
        self.pipeline_id = s.amocrm_pipeline_id
        self.status_id = s.amocrm_status_id

    def upsert_contact(self, customer: CustomerDTO) -> str:
        # Поиск по телефону (если задан), иначе создаём нового.
        try:
            if customer.phone:
                found = self.client.get("/api/v4/contacts", params={"query": customer.phone})
                items = (found.get("_embedded") or {}).get("contacts") or []
                if items:
                    return str(items[0]["id"])

            payload = [{
                "name": customer.name or "Клиент Telegram",
                "custom_fields_values": self._phone_field(customer.phone),
            }]
            created = self.client.post("/api/v4/contacts", payload)
            return str(created["_embedded"]["contacts"][0]["id"])
        except httpx.HTTPError as e:
            raise IntegrationError(f"amoCRM upsert_contact: {e}") from e

    def create_lead(self, order: OrderDTO) -> str:
        try:
            contact_id = order.customer.crm_contact_id or self.upsert_contact(order.customer)
            lead: dict = {
                "name": f"Заказ #{order.local_id} из Telegram",
                "price": int(order.total),
                "_embedded": {"contacts": [{"id": int(contact_id)}]},
            }
            if self.pipeline_id:
                lead["pipeline_id"] = int(self.pipeline_id)
            if self.status_id:
                lead["status_id"] = int(self.status_id)

            created = self.client.post("/api/v4/leads", [lead])
            lead_id = str(created["_embedded"]["leads"][0]["id"])

            # Добавляем примечание с составом заказа и адресом.
            note_text = self._compose_note(order)
            self.client.post(
                f"/api/v4/leads/{lead_id}/notes",
                [{"note_type": "common", "params": {"text": note_text}}],
            )
            return lead_id
        except httpx.HTTPError as e:
            raise IntegrationError(f"amoCRM create_lead: {e}") from e

    def update_lead_status(self, lead_id: str, status: str) -> None:
        if not self.status_id:
            return
        try:
            self.client.patch(f"/api/v4/leads/{lead_id}", {"status_id": int(self.status_id)})
        except httpx.HTTPError as e:
            raise IntegrationError(f"amoCRM update_lead_status: {e}") from e

    # --- helpers ---
    @staticmethod
    def _phone_field(phone: Optional[str]):
        if not phone:
            return []
        return [{"field_code": "PHONE", "values": [{"value": phone, "enum_code": "WORK"}]}]

    @staticmethod
    def _compose_note(order: OrderDTO) -> str:
        lines = "\n".join(f"• {ln.title} ×{ln.quantity} — {ln.price:.0f} ₽" for ln in order.lines)
        parts = [
            f"Заказ #{order.local_id}",
            f"Сумма: {order.total:.0f} ₽",
            f"Оплачен: {'да' if order.paid else 'нет'}",
            "",
            "Состав:",
            lines,
            "",
            f"Получатель: {order.customer.name}, {order.customer.phone}",
            f"Адрес: {order.delivery_address}",
        ]
        if order.comment:
            parts.append(f"Открытка/комментарий: {order.comment}")
        return "\n".join(parts)
