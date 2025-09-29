from app.db.dao import UserDAO
from app.db.models import User
from app.config import settings
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from app.bot.schemas import UserFilterModel
from aiogram.dispatcher.router import Router
from app.db.database import async_session_maker
from aiogram.types import Message, CallbackQuery
from app.bot.middlewares.is_admin import CheckIsAdmin
from app.bot.routers.user_routers.shop_router import shop_router
from app.bot.keyboards.inline_kb import BackToMenuCallback, main_menu_kb
from app.bot.routers.admin_routers.create_catalog_router import catalog_router


main_router = Router()

catalog_router.message.middleware(CheckIsAdmin())
main_router.include_router(catalog_router)
main_router.include_router(shop_router)


@main_router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    admins = settings.ADMIN_IDS

    try:
        user_id = message.from_user.id
        async with async_session_maker() as session:
            user_info = await UserDAO.get_by_id(session=session, obj_id=user_id)

        if user_info:
            values = UserFilterModel(
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
            )
            async with async_session_maker() as session:
                await UserDAO.update_by_id(
                    session=session,
                    obj_id=user_id,
                    values=values,
                )
            await message.answer(
                text=f"👤 Личный кабинет | 🆔 ID: <code>{message.from_user.id}</code>\n\n👇 Выберите действие:",
                reply_markup=main_menu_kb(is_admin=user_id in admins),
                parse_mode="HTML",
            )
            return

        values = UserFilterModel(
            id=user_id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
            role=User.Role.admin if user_id in admins else User.Role.user,
        )
        async with async_session_maker() as session:
            await UserDAO.add(session=session, values=values)
        await message.answer(
            text=f"😎Добро пожаловать, <b>{message.from_user.first_name}</b>\n👤 Личный кабинет | 🆔 ID: <code>{message.from_user.id}</code>\n\n👇 Выберите действие:",
            reply_markup=main_menu_kb(is_admin=user_id in admins),
            parse_mode="HTML",
        )
        return

    except Exception as e:
        await message.answer(
            text=f"⚠️ Произошла ошибка при обработке вашего запроса. Пожалуйста, попробуйте снова позже.\n\n👤 Личный кабинет | 🆔 ID: <code>{message.from_user.id}</code>\n\n👇 Выберите действие:",
        )


@main_router.callback_query(BackToMenuCallback.filter())
async def back_to_menu(callback: CallbackQuery):
    admins = settings.ADMIN_IDS
    await callback.message.edit_text(
        text=f"👤 Личный кабинет | 🆔 ID: <code>{callback.from_user.id}</code>\n\n👇 Выберите действие:",
        reply_markup=main_menu_kb(is_admin=callback.from_user.id in admins),
    )
