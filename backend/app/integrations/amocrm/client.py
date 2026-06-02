"""
Тонкий клиент к amoCRM API v4.
Аутентификация: долгосрочный access_token (Bearer) из интеграции в amoCRM.
Документация: https://www.amocrm.ru/developers/content/crm_platform/api-reference
Примечание: в проде access_token обновляется через OAuth refresh — здесь
для простоты используется долгоживущий токен; refresh-флоу выносится отдельно.
"""
from typing import Any, Optional

import httpx

from ...config import get_settings


class AmoCrmClient:
    def __init__(self) -> None:
        s = get_settings()
        if not s.amocrm_base_url or not s.amocrm_access_token:
            raise RuntimeError("amoCRM: не заданы AMOCRM_BASE_URL / AMOCRM_ACCESS_TOKEN")
        self._client = httpx.Client(
            base_url=s.amocrm_base_url.rstrip("/"),
            headers={
                "Authorization": f"Bearer {s.amocrm_access_token}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    def get(self, path: str, params: Optional[dict] = None) -> dict[str, Any]:
        r = self._client.get(path, params=params)
        r.raise_for_status()
        return r.json() if r.content else {}

    def post(self, path: str, json: Any) -> dict[str, Any]:
        r = self._client.post(path, json=json)
        r.raise_for_status()
        return r.json() if r.content else {}

    def patch(self, path: str, json: Any) -> dict[str, Any]:
        r = self._client.patch(path, json=json)
        r.raise_for_status()
        return r.json() if r.content else {}
