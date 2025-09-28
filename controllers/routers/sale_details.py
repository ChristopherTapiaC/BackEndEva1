from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from services.db import get_db
from models import schemas
from controllers import crud

router = APIRouter(prefix="/sale_details", tags=["sale_details"])

@router.get("/{detail_id}", response_model=schemas.SaleDetailOut)
def get_detail(detail_id: int, db: Session = Depends(get_db)):
    detail = crud.get_sale_detail(db, detail_id)
    if not detail:
        raise HTTPException(404, "Detalle no encontrado")
    return schemas.SaleDetailOut.model_validate(detail)

@router.post("/", response_model=schemas.SaleDetailOut, status_code=status.HTTP_201_CREATED)
def create_detail(data: schemas.SaleDetailCreate, db: Session = Depends(get_db)):
    try:
        detail = crud.create_sale_detail(db, data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return schemas.SaleDetailOut.model_validate(detail)

@router.put("/{detail_id}", response_model=schemas.SaleDetailOut)
def update_detail(detail_id: int, data: schemas.SaleDetailUpdate, db: Session = Depends(get_db)):
    detail = crud.get_sale_detail(db, detail_id)
    if not detail:
        raise HTTPException(404, "Detalle no encontrado")
    try:
        detail = crud.update_sale_detail(db, detail, data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return schemas.SaleDetailOut.model_validate(detail)

@router.delete("/{detail_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_detail(detail_id: int, db: Session = Depends(get_db)):
    detail = crud.get_sale_detail(db, detail_id)
    if not detail:
        raise HTTPException(404, "Detalle no encontrado")
    crud.delete_sale_detail(db, detail)
    return
