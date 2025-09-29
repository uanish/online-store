from app.db.dao import UserDAO
from aiogram.types import Message
from aiogram import BaseMiddleware
from app.db.database import async_session_maker
from typing import Callable, Awaitable, Dict, Any, List


class CheckIsAdmin(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:

        async with async_session_maker() as session:
            admins = await UserDAO.get_admins(session=session)

        admin_ids: List[int] = [admin.id for admin in admins]

        if event.from_user.id in admin_ids:
            return await handler(event, data)
        else:
            await event.answer(
                "Только администраторы могут пользоваться этим функционалом"
            )
