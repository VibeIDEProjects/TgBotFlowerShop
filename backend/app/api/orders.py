from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from ..auth.deps import get_current_user
from ..database import get_db
from ..integrations.registry import get_payment
from ..models import User
from ..schemas import CheckoutIn, CheckoutResult, OrderOut
from ..services.order_service import create_order, mark_paid_and_push

router = APIRouter(prefix="/api", tags=["orders"])


@router.post("/checkout", response_model=CheckoutResult)
def checkout(
    payload: CheckoutIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        order, payment_url, payment_id = create_order(db, user, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return CheckoutResult(
        order=OrderOut.model_validate(order),
        payment_url=payment_url,
        payment_id=payment_id,
    )


@router.post("/payments/webhook")
async def yookassa_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Вебхук ЮKassa. В проде обязательно проверять IP-адреса ЮKassa и/или подпись.
    """
    body = await request.json()
    payment = get_payment()
    payment_id, status = payment.parse_webhook(body)
    if status in ("succeeded", "waiting_for_capture"):
        mark_paid_and_push(db, payment_id)
    return {"ok": True}


@router.get("/payments/fake-confirm", response_class=HTMLResponse)
def fake_confirm(payment_id: str, db: Session = Depends(get_db)):
    """
    Только для dev (FakePaymentProvider): имитирует успешную оплату и показывает заглушку.
    """
    mark_paid_and_push(db, payment_id)
    return HTMLResponse(
        "<html><body style='font-family:sans-serif;text-align:center;padding:40px'>"
        "<h2>✅ Оплата прошла (демо)</h2>"
        "<p>Можно вернуться в Mini App.</p></body></html>"
    )
