# Архитектура интеграций (как подменить CRM/склад)

## Идея

Магазин не знает, что под ним МойСклад, amoCRM или ЮKassa. Он работает с тремя
интерфейсами из `app/integrations/base.py`:

- `WarehouseProvider` — каталог, остатки, отгрузка (источник истины склада)
- `CrmProvider` — контакты, сделки, статусы
- `PaymentProvider` — создание платежа и разбор вебхука

Конкретная реализация выбирается в `app/integrations/registry.py` по значениям
`WAREHOUSE_PROVIDER` / `CRM_PROVIDER` из `.env`. Бизнес-логика
(`services/order_service.py`, `services/sync_service.py`) вызывает только
интерфейсы — поэтому смена системы не задевает её.

```
                    ┌─────────────────────────────┐
   API / services → │  WarehouseProvider (ABC)     │ → MoySkladProvider
                    │  CrmProvider (ABC)           │ → AmoCrmProvider
                    │  PaymentProvider (ABC)       │ → YooKassaProvider
                    └─────────────────────────────┘ → Demo*/Fake (dev)
                              ▲ registry.py выбирает по .env
```

## Как добавить новую CRM (пример: RetailCRM)

1. Создать `app/integrations/retailcrm/provider.py` с классом
   `RetailCrmProvider(CrmProvider)` и реализовать три метода:
   `upsert_contact`, `create_lead`, `update_lead_status`.
2. В `registry.py` в `get_crm()` добавить ветку:
   ```python
   if name == "retailcrm":
       from .retailcrm.provider import RetailCrmProvider
       return RetailCrmProvider()
   ```
3. В `.env` поставить `CRM_PROVIDER=retailcrm`.

Больше нигде менять ничего не нужно — ни API, ни модели, ни фронтенд.
Аналогично для склада (`get_warehouse`) и платёжки (`get_payment`).

## Обмен данными — через нейтральные DTO

Провайдеры принимают/возвращают dataclass-DTO (`ProductDTO`, `OrderDTO`,
`CustomerDTO`, `StockDTO`), а не модели БД и не «сырые» ответы внешних API.
Это разрывает связность: формат внешней системы остаётся внутри её адаптера.

## Поток заказа

1. `POST /api/checkout` → `order_service.create_order`: создаёт заказ из корзины,
   просит `PaymentProvider.create_payment`, отдаёт `payment_url`.
2. Пользователь оплачивает в ЮKassa → ЮKassa шлёт `POST /api/payments/webhook`.
3. `order_service.mark_paid_and_push`: помечает оплаченным, чистит корзину,
   списывает остаток, заводит контакт+сделку в CRM и отгрузку на складе.

Ошибки CRM/склада не «роняют» оплату — они логируются, заказ остаётся оплаченным.
В проде эти проводки стоит вынести в очередь задач с ретраями.
