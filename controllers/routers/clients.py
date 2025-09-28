from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from services.db import get_db
from models import schemas
from controllers import crud

router = APIRouter(prefix="/clients", tags=["clients"])

@router.post("/", response_model=schemas.ClientOut, status_code=status.HTTP_201_CREATED)
def create(data: schemas.ClientCreate, db: Session = Depends(get_db)):
    return crud.create_client(db, data)

@router.get("/", response_model=List[schemas.ClientOut])
def list_(db: Session = Depends(get_db)):
    return crud.list_clients(db)

@router.get("/{client_id}", response_model=schemas.ClientOut)
def get_(client_id: int, db: Session = Depends(get_db)):
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(404, "Cliente no encontrado")
    return client

@router.put("/{client_id}", response_model=schemas.ClientOut)
def update(client_id: int, data: schemas.ClientUpdate, db: Session = Depends(get_db)):
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(404, "Cliente no encontrado")
    return crud.update_client(db, client, data)

@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(client_id: int, db: Session = Depends(get_db)):
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(404, "Cliente no encontrado")
    crud.delete_client(db, client)
    return
