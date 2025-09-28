from sqlalchemy.orm import Session
from sqlalchemy import select, func, desc
from models.product import Product
from models.client import Client
from models.sale import Sale, SaleDetail
from models import schemas

# -------- Products --------
def create_product(db: Session, data: schemas.ProductCreate) -> Product:
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)

def list_products(db: Session) -> list[Product]:
    return db.execute(select(Product)).scalars().all()

def update_product(db: Session, product: Product, data: schemas.ProductUpdate) -> Product:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(product, k, v)
    db.commit()
    db.refresh(product)
    return product

def delete_product(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()

# -------- Clients --------
def create_client(db: Session, data: schemas.ClientCreate) -> Client:
    client = Client(**data.model_dump())
    db.add(client)
    db.commit()
    db.refresh(client)
    return client

def get_client(db: Session, client_id: int) -> Client | None:
    return db.get(Client, client_id)

def list_clients(db: Session) -> list[Client]:
    return db.execute(select(Client)).scalars().all()

def update_client(db: Session, client: Client, data: schemas.ClientUpdate) -> Client:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(client, k, v)
    db.commit()
    db.refresh(client)
    return client

def delete_client(db: Session, client: Client) -> None:
    db.delete(client)
    db.commit()

# -------- Sales --------
def create_sale(db: Session, payload: schemas.SaleCreate) -> Sale:
    client = db.get(Client, payload.client_id)
    if not client or not client.is_active:
        raise ValueError("Cliente inexistente o inactivo")

    sale = Sale(client_id=payload.client_id, total=0.0)
    db.add(sale)
    db.flush() # --> obtener sale.id

    total = 0.0
    for item in payload.items:
        product = db.get(Product, item.product_id)
        if not product or not product.is_active:
            raise ValueError(f"Producto {item.product_id} no existe o está inactivo")
        if product.stock < item.quantity:
            raise ValueError(f"Stock insuficiente para producto {product.name}")

        unit_price = product.price # --> precio "congelado"
        line_total = unit_price * item.quantity

        db.add(SaleDetail(
            sale_id=sale.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=unit_price,
            line_total=line_total,
        ))

        product.stock -= item.quantity # --> descuenta stock
        total += line_total

    sale.total = total
    db.commit()
    db.refresh(sale)
    return sale

def _details_for_sale(db: Session, sale_id: int) -> list[SaleDetail]:
    return db.execute(
        select(SaleDetail).where(SaleDetail.sale_id == sale_id)
    ).scalars().all()

def get_sale(db: Session, sale_id: int) -> tuple[Sale | None, list[SaleDetail]]:
    sale = db.get(Sale, sale_id)
    if not sale:
        return None, []
    details = _details_for_sale(db, sale_id)
    return sale, details

def list_sales(db: Session) -> list[tuple[Sale, list[SaleDetail]]]:
    sales = db.execute(select(Sale).order_by(Sale.id.desc())).scalars().all()
    return [(s, _details_for_sale(db, s.id)) for s in sales]

def update_sale(db: Session, sale: Sale, data: schemas.SaleUpdate) -> Sale:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(sale, k, v)
    db.commit()
    db.refresh(sale)
    return sale

def delete_sale(db: Session, sale: Sale) -> None:
    # reponer stock antes de borrar
    details = _details_for_sale(db, sale.id)
    for d in details:
        product = db.get(Product, d.product_id)
        if product:
            product.stock += d.quantity
    db.delete(sale)
    db.commit()

# -------- Reports --------
def top_products(db, limit: int = 10):
    stmt = (
        select(
            Product.id.label("product_id"),
            Product.name.label("name"),
            func.coalesce(func.sum(SaleDetail.quantity), 0).label("units_sold"),
            func.coalesce(func.sum(SaleDetail.line_total), 0.0).label("revenue"),
        )
        .join(SaleDetail, SaleDetail.product_id == Product.id, isouter=True)
        .group_by(Product.id, Product.name)
        .order_by(desc("units_sold"), desc("revenue"), Product.id)
        .limit(limit)
    )
    return db.execute(stmt).mappings().all()

def top_clients(db, limit: int = 10):
    # full_name concatenado en SQLite (||); SQLAlchemy traduce "+" a "||" en SQLite
    full_name = (Client.first_name + " " + Client.last_name).label("full_name")
    stmt = (
        select(
            Client.id.label("client_id"),
            full_name,
            func.count(Sale.id).label("sales_count"),
            func.coalesce(func.sum(Sale.total), 0.0).label("total_spent"),
        )
        .join(Sale, Sale.client_id == Client.id, isouter=True)
        .group_by(Client.id, full_name)
        .order_by(desc("sales_count"), desc("total_spent"), Client.id)
        .limit(limit)
    )
    return db.execute(stmt).mappings().all()

# -------- Sale Details --------
def get_sale_detail(db: Session, detail_id: int) -> SaleDetail | None:
    return db.get(SaleDetail, detail_id)

def create_sale_detail(db: Session, data: schemas.SaleDetailCreate) -> SaleDetail:
    sale = db.get(Sale, data.sale_id)
    if not sale:
        raise ValueError("Venta no existe")

    product = db.get(Product, data.product_id)
    if not product or not product.is_active:
        raise ValueError("Producto inexistente o inactivo")
    if product.stock < data.quantity:
        raise ValueError(f"Stock insuficiente para {product.name}")

    unit_price = product.price
    line_total = unit_price * data.quantity

    detail = SaleDetail(
        sale_id=sale.id,
        product_id=product.id,
        quantity=data.quantity,
        unit_price=unit_price,
        line_total=line_total,
    )
    db.add(detail)
    product.stock -= data.quantity
    sale.total += line_total

    db.commit()
    db.refresh(detail)
    return detail

def update_sale_detail(db: Session, detail: SaleDetail, data: schemas.SaleDetailUpdate) -> SaleDetail:
    new_qty = data.quantity
    delta = new_qty - detail.quantity
    product = db.get(Product, detail.product_id)
    sale    = db.get(Sale, detail.sale_id)

    # Ajustar stock según delta
    if delta > 0:
        if product.stock < delta:
            raise ValueError(f"Stock insuficiente para {product.name}")
        product.stock -= delta
    elif delta < 0:
        product.stock += (-delta)

    # Mantener unit_price congelado; recalcular totales
    old_line = detail.line_total
    detail.quantity  = new_qty
    detail.line_total = detail.unit_price * new_qty
    sale.total += (detail.line_total - old_line)

    db.commit()
    db.refresh(detail)
    return detail

def delete_sale_detail(db: Session, detail: SaleDetail) -> None:
    product = db.get(Product, detail.product_id)
    sale    = db.get(Sale, detail.sale_id)

    # Reponer stock y ajustar total de la venta
    if product:
        product.stock += detail.quantity
    if sale:
        sale.total -= detail.line_total

    db.delete(detail)
    db.commit()