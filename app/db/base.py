from pydantic import BaseModel
from app.db.database import Base
from sqlalchemy.future import select
from sqlalchemy import update, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from typing import TypeVar, Generic, Optional, List


T = TypeVar("T", bound=Base)


class BaseDAO(Generic[T]):
    model: type[T]

    @classmethod
    async def add(cls, session: AsyncSession, values: BaseModel) -> T:
        values_dict = values.model_dump(exclude_unset=True)
        new_instance = cls.model(**values_dict)
        session.add(new_instance)
        try:
            await session.commit()
            await session.refresh(new_instance)
            return new_instance
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def get_by_id(cls, session: AsyncSession, obj_id: int) -> Optional[T]:
        try:
            result = await session.execute(
                select(cls.model).where(cls.model.id == obj_id)
            )
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def update_by_id(
        cls, session: AsyncSession, obj_id: int, values: BaseModel
    ) -> Optional[T]:
        values_dict = values.model_dump(exclude_unset=True)
        stmt = (
            update(cls.model)
            .where(cls.model.id == obj_id)
            .values(**values_dict)
            .execution_options(synchronize_session="fetch")
        )
        try:
            await session.execute(stmt)
            await session.commit()
            return await cls.get_by_id(session, obj_id)
        except SQLAlchemyError as e:
            await session.rollback()
            raise e

    @classmethod
    async def get_all(cls, session: AsyncSession, filters: BaseModel) -> List[T]:
        filters = filters.model_dump(exclude_unset=True)
        result = await session.execute(select(cls.model).filter_by(**filters))
        return result.scalars().all()
