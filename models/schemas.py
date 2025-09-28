from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr

# -------- Product --------
class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    price: float = Field(..., ge=0)
    stock: int = Field(0, ge=0)
    is_active: bool = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    price: Optional[float] = Field(None, ge=0)
    stock: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None

class ProductOut(ProductBase):
    id: int
    model_config = {"from_attributes": True}

# -------- Client --------
class ClientBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=80)
    last_name: str = Field(..., min_length=1, max_length=80)
    email: EmailStr
    phone: Optional[str] = None
    is_active: bool = True

class ClientCreate(ClientBase):
    pass

class ClientUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=80)
    last_name: Optional[str] = Field(None, min_length=1, max_length=80)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None

class ClientOut(ClientBase):
    id: int
    model_config = {"from_attributes": True}

# -------- Sales --------
class SaleDetailIn(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)

class SaleCreate(BaseModel):
    client_id: int
    items: List[SaleDetailIn]

class SaleUpdate(BaseModel):
    client_id: Optional[int] = None

class SaleDetailOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    line_total: float
    model_config = {"from_attributes": True}

class SaleOut(BaseModel):
    id: int
    client_id: int
    created_at: datetime
    total: float
    details: List[SaleDetailOut] = []
    model_config = {"from_attributes": True}

# -------- Reports --------
from pydantic import BaseModel

class ReportTopProduct(BaseModel):
    product_id: int
    name: str
    units_sold: int
    revenue: float

class ReportTopClient(BaseModel):
    client_id: int
    full_name: str
    sales_count: int
    total_spent: float

class SaleDetailCreate(BaseModel):
    sale_id: int
    product_id: int
    quantity: int = Field(..., gt=0)

class SaleDetailUpdate(BaseModel):
    quantity: int = Field(..., gt=0)