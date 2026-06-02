# 🌷 FlowerShop — Telegram Mini App для магазина цветов

[![CI](https://github.com/VibeIDEProjects/TgBotFlowerShop/actions/workflows/ci.yml/badge.svg)](https://github.com/VibeIDEProjects/TgBotFlowerShop/actions/workflows/ci.yml)

Полноценный интернет-магазин внутри Telegram: каталог с фото, корзина,
онлайн-оплата (ЮKassa), личный кабинет и интеграции с **МойСклад** (склад)
и **amoCRM** (CRM). Архитектура позволяет подменить CRM/склад без переписывания
магазина — см. `docs/ARCHITECTURE.md`.

Что закрыто в этой версии (Фазы 0–2):
- **Фаза 0** — спецификация: `docs/PHASE0_SPEC.md`
- **Фаза 1** — MVP-магазин: каталог, корзина, оформление, оплата, личный кабинет
- **Фаза 2** — интеграции МойСклад + amoCRM за абстрактным слоем провайдеров
- **Фаза 3** (слоты доставки, открытки-предпросмотр, промокоды) — отложена

## Структура

```
backend/    FastAPI + SQLAlchemy: API, провайдеры интеграций, оплата
frontend/   React + Vite Mini App (UI в стиле Telegram)
bot/        Минимальный бот-лаунчер: кнопка «Открыть магазин»
docs/       Спецификация и описание архитектуры
```

## Быстрый запуск (demo-режим, без внешних ключей)

Бэкенд:
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # demo-провайдеры включены по умолчанию
uvicorn app.main:app --reload --port 8000
```
Каталог наполнится demo-товарами, оплата эмулируется (FakePaymentProvider),
заказ проходит весь путь до статуса «в работе».

Фронтенд:
```bash
cd frontend
npm install
npm run dev            # http://localhost:5173
```
Вне Telegram фронтенд работает в dev-режиме с фейковым пользователем
(бэкенд принимает его, пока `TELEGRAM_BOT_TOKEN` = заглушка).

## Подключение боевых сервисов

В `backend/.env`:
```
WAREHOUSE_PROVIDER=moysklad      # вместо demo
CRM_PROVIDER=amocrm              # вместо demo
MOYSKLAD_TOKEN=...
AMOCRM_BASE_URL=https://xxx.amocrm.ru
AMOCRM_ACCESS_TOKEN=...
YOOKASSA_SHOP_ID=...
YOOKASSA_SECRET_KEY=...
TELEGRAM_BOT_TOKEN=...           # реальный токен включает проверку подписи initData
```

## Запуск в Telegram

1. Создать бота в @BotFather, получить токен.
2. Захостить фронтенд по HTTPS (Telegram требует https для Mini App).
3. В @BotFather задать Web App URL (Bot Settings → Menu Button / Web App).
4. Прописать домен бэкенда в `CORS_ORIGINS` и `YOOKASSA_RETURN_URL`.
5. Настроить вебхук ЮKassa на `POST /api/payments/webhook`.

## Деплой

### Docker-образы (ghcr.io)
Workflow `.github/workflows/release.yml` собирает и публикует образы в GitHub
Container Registry при пуше тега `v*` (или вручную из вкладки Actions):

```
ghcr.io/vibeideprojects/flowershop-backend:<tag>
ghcr.io/vibeideprojects/flowershop-bot:<tag>
ghcr.io/vibeideprojects/flowershop-frontend:<tag>
```

Выпуск версии:
```bash
git tag v0.1.0 && git push origin v0.1.0
```

> ghcr.io — это хранилище образов, а не среда запуска. Чтобы получить живой
> магазин, образы нужно где-то запустить (см. ниже).

### Вариант A — VPS + Caddy (авто-HTTPS)
Готовый прод-стек в `deploy/`: тянет образы из ghcr.io и поднимает Caddy с
автоматическим Let's Encrypt. Нужен домен, указывающий на сервер, и открытые
порты 80/443.

```bash
cd deploy
cp .env.prod.example .env          # заполнить DOMAIN, TAG, пароль БД
#   и в общем ../.env: WEBAPP_URL=https://<DOMAIN>, YOOKASSA_RETURN_URL, токен бота
docker compose -f docker-compose.prod.yml --env-file .env up -d
```
Caddy маршрутизирует `/api/*` на бэкенд, остальное — на фронтенд; HTTPS поднимется сам.

### Вариант B — PaaS (Railway / Render / Fly.io)
Быстрее для демо: HTTPS и домен из коробки. Деплоить можно из этого репозитория
(каждый сервис — свой Dockerfile) или из опубликованных образов ghcr.io.
После деплоя пропишите `WEBAPP_URL` на выданный платформой https-домен.

После любого варианта: в @BotFather задайте Web App URL = адрес фронтенда,
а вебхук ЮKassa — на `https://<домен>/api/payments/webhook`.

## Что осталось доделать до прод-боя
- МойСклад `reserve_or_ship`: подставить meta организации/склада конкретного аккаунта (помечено TODO).
- amoCRM: добавить OAuth refresh токена (сейчас долгоживущий токен).
- ЮKassa: проверка IP/подписи вебхука, корректные ставки НДС в чеке.
- Синхронизация каталога по расписанию (Celery/cron) и тянуть картинки товаров из МойСклад.
- Картинки товаров и медиа — вынести на S3/CDN.
