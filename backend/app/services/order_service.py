"""
Бизнес-логика оформления заказа. Координирует БД, оплату, CRM и склад
через интерфейсы провайдеров (registry), не зная их конкретных реализаций.
"""
from sqlalchemy.orm import Session

from ..integrations.base import (
    CustomerDTO,
    IntegrationError,
    OrderDTO,
    OrderLineDTO,
)
from ..integrations.registry import get_crm, get_payment, get_warehouse
from ..models import CartItem, Order, OrderItem, OrderStatus, Product, User
from ..schemas import CheckoutIn


def _to_order_dto(order: Order, user: User, paid: bool = False) -> OrderDTO:
    lines = [
        OrderLineDTO(
            external_id=item.product.external_id if item.product else "",
            title=item.title,
            price=item.price,
            quantity=item.quantity,
        )
        for item in order.items
    ]
    customer = CustomerDTO(
        name=order.recipient or f"{user.first_name} {user.last_name}".strip(),
        phone=order.phone,
        telegram_username=user.username,
        crm_contact_id=user.crm_contact_id,
    )
    return OrderDTO(
        local_id=order.id,
        total=order.total,
        lines=lines,
        customer=customer,
        delivery_address=order.address,
        comment=order.comment,
        paid=paid,
    )


def create_order(db: Session, user: User, data: CheckoutIn) -> tuple[Order, str, str]:
    """
    Создаёт заказ из корзины и инициирует оплату.
    Возвращает (order, payment_url, payment_id).
    """
    items = db.query(CartItem).filter(CartItem.user_id == user.id).all()
    if not items:
        raise ValueError("Корзина пуста")

    # Проверка остатков перед оформлением.
    for it in items:
        if it.product is None or not it.product.is_active:
            raise ValueError("Товар недоступен")
        if it.product.stock < it.quantity:
            raise ValueError(f"Недостаточно остатка: {it.product.title}")

    total = sum(it.product.price * it.quantity for it in items)
    order = Order(
        user_id=user.id,
        status=OrderStatus.NEW.value,
        total=total,
        recipient=data.recipient,
        phone=data.phone,
        address=data.address,
        comment=data.comment,
    )
    db.add(order)
    db.flush()  # получаем order.id

    for it in items:
        db.add(OrderItem(
            order_id=order.id,
            product_id=it.product_id,
            title=it.product.title,
            price=it.product.price,
            quantity=it.quantity,
        ))

    db.commit()
    db.refresh(order)

    # Инициируем оплату.
    payment = get_payment()
    dto = _to_order_dto(order, user, paid=False)
    result = payment.create_payment(dto, return_url="")
    order.payment_id = result.payment_id
    db.commit()

    return order, result.confirmation_url, result.payment_id


def mark_paid_and_push(db: Session, payment_id: str) -> None:
    """
    Вызывается из вебхука оплаты. Помечает заказ оплаченным,
    списывает корзину, заводит сделку в CRM и отгрузку на складе.
    """
    order = db.query(Order).filter(Order.payment_id == payment_id).first()
    if order is None or order.status != OrderStatus.NEW.value:
        return

    order.status = OrderStatus.PAID.value
    db.commit()

    user = db.query(User).filter(User.id == order.user_id).first()

    # Чистим корзину пользователя.
    db.query(CartItem).filter(CartItem.user_id == order.user_id).delete()

    # Списываем остатки локально (склад спишет при отгрузке).
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.stock = max(product.stock - item.quantity, 0)
    db.commit()

    dto = _to_order_dto(order, user, paid=True)

    # CRM: контакт + сделка. Ошибки интеграции не должны рушить оплату — логируем мягко.
    try:
        crm = get_crm()
        contact_id = crm.upsert_contact(dto.customer)
        if user and not user.crm_contact_id:
            user.crm_contact_id = contact_id
            dto.customer.crm_contact_id = contact_id
            db.commit()
        order.crm_lead_id = crm.create_lead(dto)
        db.commit()
    except IntegrationError as e:
        print(f"[CRM] не удалось провести заказ #{order.id}: {e}")

    # Склад: отгрузка/резерв.
    try:
        warehouse = get_warehouse()
        order.warehouse_order_id = warehouse.reserve_or_ship(dto)
        db.commit()
    except IntegrationError as e:
        print(f"[WAREHOUSE] не удалось создать отгрузку для #{order.id}: {e}")

    order.status = OrderStatus.PROCESSING.value
    db.commit()
