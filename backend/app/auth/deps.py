from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import User
from .telegram import TelegramAuthError, extract_user

settings = get_settings()

# Для удобной локальной разработки. В проде держать False.
ALLOW_INSECURE_DEV = settings.telegram_bot_token == "123456:CHANGE_ME"


def get_current_user(
    authorization: str = Header(default=""),
    db: Session = Depends(get_db),
) -> User:
    """
    Ожидает заголовок:  Authorization: tma <initData>
    где <initData> — строка window.Telegram.WebApp.initData.
    """
    if not authorization.startswith("tma "):
        raise HTTPException(status_code=401, detail="Missing tma authorization header")

    init_data = authorization[4:]
    try:
        tg_user = extract_user(init_data, settings.telegram_bot_token, ALLOW_INSECURE_DEV)
    except TelegramAuthError as e:
        raise HTTPException(status_code=401, detail=f"Invalid Telegram auth: {e}")

    if not tg_user or "id" not in tg_user:
        raise HTTPException(status_code=401, detail="No Telegram user in initData")

    user = db.query(User).filter(User.telegram_id == tg_user["id"]).first()
    if user is None:
        user = User(
            telegram_id=tg_user["id"],
            first_name=tg_user.get("first_name", ""),
            last_name=tg_user.get("last_name", ""),
            username=tg_user.get("username", ""),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
