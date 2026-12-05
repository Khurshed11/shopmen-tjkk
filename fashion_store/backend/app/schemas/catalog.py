from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class VariantIn(BaseModel):
    size: str = Field(min_length=1, max_length=32)
    color: str = Field(min_length=1, max_length=64)
    sku: str = Field(min_length=2, max_length=100)
    stock: int = Field(ge=0)

class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str = ""
    sku: str = Field(min_length=2, max_length=80)
    category_id: int | None = None
    price: Decimal = Field(gt=0)
    old_price: Decimal | None = None
    currency: str = Field(default="TJS", min_length=3, max_length=3)
    material: str | None = None
    is_published: bool = False
    variants: list[VariantIn] = []
    images: list[str] = []

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    sku: str
    category_id: int | None
    price: Decimal
    old_price: Decimal | None
    currency: str
    material: str | None
    is_published: bool
    images: list[str] = []
    variants: list[dict] = []
