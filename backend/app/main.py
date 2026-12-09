from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine, SessionLocal
from app import models  # noqa: F401 - ensures all models are registered before create_all
from app.services.settings_service import ensure_defaults

from app.routes import (
    auth, addresses, restaurants, cart, orders, payments, containers,
    restaurant_dashboard, admin, coupons, loyalty, notifications, support,
    restaurant_applications,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Home Mandi API",
    description="Backend for the Home Mandi restaurant ordering platform (demo build).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    # The Vite dev server auto-picks a different port when its default is already in use,
    # so any localhost/127.0.0.1 port is allowed in addition to the configured origin(s) above.
    # This regex only ever matches localhost, so it stays harmless once deployed.
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        ensure_defaults(db)
    finally:
        db.close()


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "home-mandi-api"}


app.include_router(auth.router)
app.include_router(addresses.router)
app.include_router(restaurants.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(containers.router)
app.include_router(restaurant_dashboard.router)
app.include_router(admin.router)
app.include_router(coupons.router)
app.include_router(loyalty.router)
app.include_router(notifications.router)
app.include_router(support.router)
app.include_router(restaurant_applications.router)
