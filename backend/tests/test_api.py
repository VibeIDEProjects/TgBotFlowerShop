"""
Сквозной тест магазина в demo-режиме (без внешних ключей):
каталог → корзина → оформление → оплата (эмуляция) → история заказов.
Соответствует критериям приёмки из docs/PHASE0_SPEC.md.
"""
import json

import pytest
from fastapi.testclient import TestClient

from app.main import app

# В demo-режиме TELEGRAM_BOT_TOKEN = заглушка → авторизация принимает dev-пользователя.
INIT_DATA = "user=" + json.dumps({"id": 777, "first_name": "Тест", "username": "tester"})
AUTH = {"Authorization": f"tma {INIT_DATA}"}


@pytest.fixture()
def client():
    # Контекстный менеджер запускает lifespan: init_db + синхронизацию каталога.
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_catalog_not_empty(client):
    r = client.get("/api/catalog")
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_categories(client):
    r = client.get("/api/catalog/categories")
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_full_purchase_flow(client):
    products = client.get("/api/catalog").json()
    pid = products[0]["id"]

    # добавляем в корзину
    cart = client.post("/api/cart/items", json={"product_id": pid, "quantity": 2}, headers=AUTH).json()
    assert cart["total"] == products[0]["price"] * 2
    assert len(cart["items"]) == 1

    # оформляем
    r = client.post("/api/checkout", headers=AUTH, json={
        "recipient": "Мария", "phone": "+79991234567",
        "address": "Москва, ул. Цветочная, 1", "comment": "С праздником!",
    })
    assert r.status_code == 200
    co = r.json()
    assert co["order"]["status"] == "new"
    assert co["payment_id"]

    # эмулируем успешную оплату
    client.get(f"/api/payments/fake-confirm?payment_id={co['payment_id']}")

    # заказ перешёл в работу, корзина пуста
    orders = client.get("/api/account/orders", headers=AUTH).json()
    assert orders[0]["status"] in ("paid", "processing")
    assert client.get("/api/cart", headers=AUTH).json()["items"] == []


def test_checkout_empty_cart_rejected(client):
    # отдельный пользователь с пустой корзиной
    other = "user=" + json.dumps({"id": 888, "first_name": "Пусто"})
    r = client.post("/api/checkout", headers={"Authorization": f"tma {other}"}, json={
        "recipient": "X", "phone": "+70000000000", "address": "addr", "comment": "",
    })
    assert r.status_code == 400
