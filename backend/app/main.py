from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import account, cart, catalog, orders
from .config import get_settings
from .database import SessionLocal, init_db
from .services.sync_service import sync_catalog

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Первичная синхронизация каталога из склада (demo/МойСклад) в локальную БД.
    db = SessionLocal()
    try:
        count = sync_catalog(db)
        print(f"[startup] синхронизировано товаров: {count}")
    except Exception as e:  # noqa: BLE001
        print(f"[startup] синхронизация каталога пропущена: {e}")
    finally:
        db.close()
    yield


app = FastAPI(title="FlowerShop Mini App API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog.router)
app.include_router(cart.router)
app.include_router(account.router)
app.include_router(orders.router)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "warehouse": settings.warehouse_provider,
        "crm": settings.crm_provider,
    }
