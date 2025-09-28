from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from services.db import get_db
from models import schemas
from controllers import crud

router = APIRouter(prefix="/sales", tags=["sales"])

@router.post("/", response_model=schemas.SaleOut, status_code=status.HTTP_201_CREATED)
def create_sale(data: schemas.SaleCreate, db: Session = Depends(get_db)):
    try:
        sale = crud.create_sale(db, data)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    # armar respuesta con detalles
    _, details = crud.get_sale(db, sale.id)
    return schemas.SaleOut(
        id=sale.id, client_id=sale.client_id, created_at=sale.created_at,
        total=sale.total,
        details=[schemas.SaleDetailOut.model_validate(d) for d in details]
    )

@router.get("/", response_model=List[schemas.SaleOut])
def list_sales(db: Session = Depends(get_db)):
    rows = crud.list_sales(db)
    out: List[schemas.SaleOut] = []
    for sale, details in rows:
        out.append(schemas.SaleOut(
            id=sale.id, client_id=sale.client_id, created_at=sale.created_at,
            total=sale.total,
            details=[schemas.SaleDetailOut.model_validate(d) for d in details]
        ))
    return out

@router.get("/{sale_id}", response_model=schemas.SaleOut)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    sale, details = crud.get_sale(db, sale_id)
    if not sale:
        raise HTTPException(404, "Venta no encontrada")
    return schemas.SaleOut(
        id=sale.id, client_id=sale.client_id, created_at=sale.created_at,
        total=sale.total,
        details=[schemas.SaleDetailOut.model_validate(d) for d in details]
    )

@router.put("/{sale_id}", response_model=schemas.SaleOut)
def update_sale(sale_id: int, data: schemas.SaleUpdate, db: Session = Depends(get_db)):
    sale, details = crud.get_sale(db, sale_id)
    if not sale:
        raise HTTPException(404, "Venta no encontrada")
    sale = crud.update_sale(db, sale, data)
    _, details = crud.get_sale(db, sale.id)
    return schemas.SaleOut(
        id=sale.id, client_id=sale.client_id, created_at=sale.created_at,
        total=sale.total,
        details=[schemas.SaleDetailOut.model_validate(d) for d in details]
    )

@router.delete("/{sale_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    sale, _ = crud.get_sale(db, sale_id)
    if not sale:
        raise HTTPException(404, "Venta no encontrada")
    crud.delete_sale(db, sale)
    return
