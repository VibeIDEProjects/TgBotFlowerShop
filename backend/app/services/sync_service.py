"""
Синхронизация каталога и остатков из склада (МойСклад/demo) в локальную таблицу products.
Локальный кэш нужен, чтобы каталог открывался мгновенно и не зависел от доступности склада.
Запускается при старте (seed) и по расписанию/вебхуку (в проде — Celery/cron).
"""
from sqlalchemy.orm import Session

from ..integrations.registry import get_warehouse
from ..models import Product


def sync_catalog(db: Session) -> int:
    warehouse = get_warehouse()
    catalog = warehouse.fetch_catalog()
    stock_map = {s.external_id: s.stock for s in warehouse.fetch_stock()}

    count = 0
    for dto in catalog:
        product = db.query(Product).filter(Product.external_id == dto.external_id).first()
        if product is None:
            product = Product(external_id=dto.external_id)
            db.add(product)
        product.sku = dto.sku
        product.title = dto.title
        product.description = dto.description
        product.category = dto.category
        product.image_url = dto.image_url
        product.price = dto.price
        product.stock = stock_map.get(dto.external_id, dto.stock)
        product.is_active = dto.is_active
        count += 1

    db.commit()
    return count


def sync_stock(db: Session) -> int:
    """Лёгкая синхронизация только остатков (для частого запуска)."""
    warehouse = get_warehouse()
    updated = 0
    for s in warehouse.fetch_stock():
        product = db.query(Product).filter(Product.external_id == s.external_id).first()
        if product:
            product.stock = s.stock
            updated += 1
    db.commit()
    return updated
