from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth.deps import get_current_user
from ..database import get_db
from ..models import CartItem, Product, User
from ..schemas import CartItemIn, CartItemOut, CartOut

router = APIRouter(prefix="/api/cart", tags=["cart"])


def _build_cart(db: Session, user: User) -> CartOut:
    items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    out_items = []
    total = 0.0
    for it in items:
        if not it.product:
            continue
        line_total = it.product.price * it.quantity
        total += line_total
        out_items.append(CartItemOut(
            product_id=it.product_id,
            title=it.product.title,
            price=it.product.price,
            image_url=it.product.image_url,
            quantity=it.quantity,
            line_total=line_total,
        ))
    return CartOut(items=out_items, total=total)


@router.get("", response_model=CartOut)
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _build_cart(db, user)


@router.post("/items", response_model=CartOut)
def add_item(
    payload: CartItemIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product or not product.is_active:
        raise HTTPException(status_code=404, detail="Товар недоступен")
    if payload.quantity < 1:
        raise HTTPException(status_code=400, detail="Количество должно быть ≥ 1")

    item = (
        db.query(CartItem)
        .filter(CartItem.user_id == user.id, CartItem.product_id == payload.product_id)
        .first()
    )
    if item:
        item.quantity = payload.quantity
    else:
        item = CartItem(user_id=user.id, product_id=payload.product_id, quantity=payload.quantity)
        db.add(item)
    db.commit()
    return _build_cart(db, user)


@router.delete("/items/{product_id}", response_model=CartOut)
def remove_item(
    product_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(CartItem).filter(
        CartItem.user_id == user.id, CartItem.product_id == product_id
    ).delete()
    db.commit()
    return _build_cart(db, user)


@router.delete("", response_model=CartOut)
def clear_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(CartItem).filter(CartItem.user_id == user.id).delete()
    db.commit()
    return _build_cart(db, user)
