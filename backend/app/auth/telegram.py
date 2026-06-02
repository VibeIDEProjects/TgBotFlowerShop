"""
Проверка подлинности initData, который Telegram Mini App передаёт фронтенду.
Алгоритм — из официальной документации Telegram WebApp:
  secret_key = HMAC_SHA256(key="WebAppData", message=bot_token)
  hash       = HMAC_SHA256(key=secret_key, message=data_check_string)
data_check_string — пары key=value (кроме hash), отсортированные по ключу и склеенные \n.
"""
import hashlib
import hmac
import json
import time
from typing import Optional
from urllib.parse import parse_qsl


class TelegramAuthError(Exception):
    pass


def parse_and_validate(init_data: str, bot_token: str, max_age_seconds: int = 86400) -> dict:
    if not init_data:
        raise TelegramAuthError("empty initData")

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise TelegramAuthError("no hash in initData")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calc_hash, received_hash):
        raise TelegramAuthError("bad hash")

    auth_date = int(pairs.get("auth_date", "0"))
    if max_age_seconds and (time.time() - auth_date) > max_age_seconds:
        raise TelegramAuthError("initData expired")

    user_raw = pairs.get("user")
    user = json.loads(user_raw) if user_raw else {}
    return {"user": user, "auth_date": auth_date, "raw": pairs}


def extract_user(init_data: str, bot_token: str, allow_insecure_dev: bool = False) -> Optional[dict]:
    """
    Возвращает dict с данными пользователя Telegram.
    allow_insecure_dev=True позволяет работать без подписи (только для локальной разработки!).
    """
    try:
        data = parse_and_validate(init_data, bot_token)
        return data["user"]
    except (TelegramAuthError, ValueError):
        if allow_insecure_dev:
            # Dev-режим: пробуем достать user без проверки подписи.
            try:
                pairs = dict(parse_qsl(init_data, keep_blank_values=True))
                user_raw = pairs.get("user")
                return json.loads(user_raw) if user_raw else None
            except ValueError:
                return None
        raise
