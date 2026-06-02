"""
Тонкий клиент к МойСклад JSON API 1.2.
Аутентификация: Bearer-токен (рекомендуется) либо Basic (логин/пароль).
Документация: https://dev.moysklad.ru/doc/api/remap/1.2/
"""
import base64
from typing import Any, Optional

import httpx

from ...config import get_settings

BASE = "https://api.moysklad.ru/api/remap/1.2"


class MoySkladClient:
    def __init__(self) -> None:
        s = get_settings()
        if s.moysklad_token:
            auth_header = f"Bearer {s.moysklad_token}"
        elif s.moysklad_login and s.moysklad_password:
            raw = f"{s.moysklad_login}:{s.moysklad_password}".encode()
            auth_header = "Basic " + base64.b64encode(raw).decode()
        else:
            raise RuntimeError("МойСклад: не заданы MOYSKLAD_TOKEN или логин/пароль")

        self._client = httpx.Client(
            base_url=BASE,
            headers={
                "Authorization": auth_header,
                "Accept": "application/json;charset=utf-8",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    def get(self, path: str, params: Optional[dict] = None) -> dict[str, Any]:
        r = self._client.get(path, params=params)
        r.raise_for_status()
        return r.json()

    def post(self, path: str, json: dict) -> dict[str, Any]:
        r = self._client.post(path, json=json)
        r.raise_for_status()
        return r.json()
