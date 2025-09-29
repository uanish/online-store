import enum
from typing import Optional
from app.db.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import (
    BigInteger,
    Boolean,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    deleted: Mapped[bool] = mapped_column(Boolean, nullable=False)

    # products: Mapped[list["Product"]] = relationship(
    #     "Product",
    #     back_populates="category",
    # )


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image_path: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(BigInteger, nullable=False)
    deleted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"), nullable=False
    )

    # category: Mapped["Category"] = relationship("Category", back_populates="products")


class User(Base):
    class Role(enum.Enum):
        admin = "admin"
        user = "user"

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[Optional[str]] = mapped_column(String, nullable=True, default=None)
    first_name: Mapped[str] = mapped_column(String, nullable=False)
    last_name: Mapped[Optional[str]] = mapped_column(
        String, nullable=True, default=None
    )
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False, default=Role.user)


class CartItem(Base):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


# class Order(Base):
#     __tablename__ = "orders"
#     id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey("users.id"))
#     order_number = Column(String, unique=True)
#     total_amount = Column(Numeric(10, 2))
#     status = Column(String, default="NEW")
#     delivery_method = Column(String)
#     created_at = Column(DateTime, server_default=func.now())
#     contact_name = Column(String)
#     contact_phone = Column(String)
#     contact_address = Column(String)


# class OrderItem(Base):
#     __tablename__ = "order_items"
#     id = Column(Integer, primary_key=True)
#     order_id = Column(Integer, ForeignKey("orders.id"))
#     product_id = Column(Integer)
#     product_title = Column(String)
#     price = Column(Numeric(10, 2))
#     quantity = Column(Integer)
