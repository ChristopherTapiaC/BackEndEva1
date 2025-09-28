from datetime import datetime
from fastapi import FastAPI
from services.db import Base, engine, SessionLocal
from models.seed_data import SEED_DATA
from models.product import Product
from controllers.routers import products as products_router
from controllers.routers import clients as clients_router
from controllers.routers import sales as sales_router
from controllers.routers import reports as reports_router
from controllers.routers import sale_details as sale_details_router

# Crear instancia FastAPI
app = FastAPI(title="Mi primera API en Python")

@app.on_event("startup")
def on_startup():
    # Crear tablas si no existen
    Base.metadata.create_all(bind=engine)
    # Semillas: insertar solo si la tabla está vacía
    with SessionLocal() as db:
        if db.query(Product).count() == 0:
            for k, v in SEED_DATA.items():
                db.add(Product(
                    id=k,
                    name=v["name"],
                    price=v["price"],
                    stock=v["stock"],
                    is_active=v.get("is_active", True)
                ))
            db.commit()

# Incluir rutas
app.include_router(products_router.router)
app.include_router(clients_router.router)
app.include_router(sales_router.router)
app.include_router(reports_router.router)
app.include_router(sale_details_router.router)

@app.get("/")
def root():
    return {"status":"Nuestra api está ok","docs":"/docs"}
