from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from services.db import get_db
from models import schemas
from controllers import crud

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/top-products", response_model=List[schemas.ReportTopProduct])
def get_top_products(limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    rows = crud.top_products(db, limit=limit)
    # rows ya viene como dict mapeado -> lo convertimos a los schemas
    return [schemas.ReportTopProduct(**r) for r in rows]

@router.get("/top-clients", response_model=List[schemas.ReportTopClient])
def get_top_clients(limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    rows = crud.top_clients(db, limit=limit)
    return [schemas.ReportTopClient(**r) for r in rows]
