from typing import Optional
from pydantic import BaseModel
from app.db.models import User


class UserFilterModel(BaseModel):
    id: Optional[int] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[User.Role] = None


class CategoryFilterModel(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    deleted: Optional[bool] = None


class ProductFilterModel(BaseModel):
    id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    image_path: Optional[str] = None
    price: Optional[float] = None
    deleted: Optional[bool] = None
    category_id: Optional[int] = None


class CartItemFilterModel(BaseModel):
    id: Optional[int] = None
    user_id: Optional[int] = None
    product_id: Optional[int] = None
    quantity: Optional[int] = None
