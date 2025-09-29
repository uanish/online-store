from sqlalchemy import select
from app.db.base import BaseDAO
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User, Category, Product, CartItem


class UserDAO(BaseDAO[User]):
    model = User

    @classmethod
    async def get_admins(cls, session: AsyncSession) -> list[User]:
        result = await session.execute(
            select(cls.model).where(cls.model.role == cls.model.Role.admin)
        )
        return result.scalars().all()


class CategoryDAO(BaseDAO[Category]):
    model = Category


class ProductDao(BaseDAO[Product]):
    model = Product

    @classmethod
    async def get_products_by_category_id(
        cls, category_id: int, session: AsyncSession
    ) -> list[Product]:
        result = await session.execute(
            select(cls.model).where(cls.model.category_id == category_id)
        )
        return result.scalars().all()


class CartItemDAO(BaseDAO[CartItem]):
    model = CartItem

    @classmethod
    async def get_cart_item_by_product_id(
        cls, product_id: int, user_id: int, session: AsyncSession
    ) -> CartItem:
        result = await session.execute(
            select(cls.model).where(
                cls.model.product_id == product_id, cls.model.user_id == user_id
            )
        )
        return result.scalars().one_or_none()
