from aiogram import F
from app.bot.keyboards.markup_kb import request_contact_kb, to_admin_panel_text_dict
from app.bot.schemas import CategoryFilterModel, ProductFilterModel
from app.db.dao import CategoryDAO, ProductDao
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.dispatcher.router import Router
from app.db.database import async_session_maker
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery
from app.bot.keyboards.inline_kb import (
    CategoryCallback,
    MainMenuCallback,
    admin_menu_kb,
    categories_kb,
    AdministrationMenuCallback,
    back_to_admin_menu,
)

catalog_router = Router()


# TODO: обраотка ошибок на возможно удаление сообщени



class AddProduct(StatesGroup):
    name = State()
    description = State()
    price = State()
    photo = State()
    category = State()


class AddCategory(StatesGroup):
    name = State()




@catalog_router.callback_query(MainMenuCallback.filter(F.action == "admin_panel"))
async def category_callback(query: CallbackQuery, state: FSMContext):
    await state.clear()

    await query.message.edit_text(
        text="👇 Выберите действие из меню ниже:",
        reply_markup=admin_menu_kb(),
    )
    return

@catalog_router.callback_query(
    AdministrationMenuCallback.filter(F.action == "add_category")
)
async def category_callback(query: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.set_state(AddCategory.name)
    
    send_message = await query.message.edit_text(
        text="Напишите название категории", reply_markup=back_to_admin_menu()
    )
    await state.update_data(prev_message_id=send_message.message_id)
    return



@catalog_router.message(F.text, StateFilter(AddCategory.name))
async def add_product_name(message: Message, state: FSMContext):
    category_name = message.text.strip()
    data = await state.get_data()

    async with async_session_maker() as session:
        await CategoryDAO.add(
            session=session,
            values=CategoryFilterModel(name=category_name, deleted=False),
        )
    
    await message.bot.edit_message_reply_markup(
        chat_id=message.chat.id,
        message_id=data["prev_message_id"],
        reply_markup=None
    )

    await message.answer(
        text=f"📁 Категория '{category_name}' создана!\n\n👇 Что дальше?",
        reply_markup=admin_menu_kb(),
    )

    await state.clear()




@catalog_router.callback_query(
    AdministrationMenuCallback.filter(F.action == "add_product")
)
async def category_callback(query: CallbackQuery, state: FSMContext):
    await state.clear()

    async with async_session_maker() as session:
        categories = await CategoryDAO.get_all(session=session, filters=CategoryFilterModel(deleted=False))

    if not categories:
        await query.message.edit_text(
            "⚠️ Сначала добавьте категории.",
            reply_markup=back_to_admin_menu()
        )
        await state.clear()
        return

    await state.set_state(AddProduct.category)
    await query.message.edit_text(
        "Выберите категорию товара:",
        reply_markup=categories_kb(categories=categories, changed=True),
    )
    return



@catalog_router.message(F.text, StateFilter(AddProduct.name))
async def add_product_name(message: Message, state: FSMContext):
    category_name = message.text.strip()
    data = await state.get_data()

    async with async_session_maker() as session:
        await CategoryDAO.add(
            session=session,
            values=CategoryFilterModel(name=category_name, deleted=False),
        )
    
    await message.bot.edit_message_reply_markup(
        chat_id=message.chat.id,
        message_id=data["prev_message_id"],
        reply_markup=None
    )

    await message.answer(
        text=f"📁 Категория '{category_name}' создана!\n\n👇 Что дальше?",
        reply_markup=admin_menu_kb(),
    )

    await state.clear()





@catalog_router.message(F.text, StateFilter(AddProduct.description))
async def add_product_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text.strip())
    await state.set_state(AddProduct.price)
    await message.answer("Введите цену товара (например: 199.99):")


@catalog_router.message(F.text, StateFilter(AddProduct.price))
async def add_product_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
        await state.update_data(price=price)
        await state.set_state(AddProduct.photo)
        await message.answer("Пришлите фото товара:")
    except:
        await message.answer("Цена товара должна быть числом. Попробуйте снова.")


@catalog_router.message(F.photo, StateFilter(AddProduct.photo))
async def set_main_photo(message: Message, state: FSMContext):
    await state.update_data(photo=message.photo[-1].file_id)
    async with async_session_maker() as session:
        categories = await CategoryDAO.get_all(session=session)

    if not categories:
        await message.answer("⚠️ Сначала добавьте категории.")
        await state.clear()
        return

    await state.set_state(AddProduct.category)
    await message.answer(
        "Выберите категорию товара:",
        reply_markup=categories_kb(categories=categories),
    )


@catalog_router.callback_query(
    CategoryCallback.filter(), StateFilter(AddProduct.category)
)
async def category_callback(
    query: CallbackQuery, callback_data: CategoryCallback, state: FSMContext
):
    category_id = callback_data.id
    data = await state.get_data()

    async with async_session_maker() as session:
        await ProductDao.add(
            session=session,
            values=ProductFilterModel(
                title=data.get("name"),
                description=data.get("description"),
                image_path=data.get("photo"),
                price=data.get("price"),
                category_id=category_id,
                deleted=False,
            ),
        )

    await query.message.edit_reply_markup(reply_markup=None)
    await query.message.answer(
        f"✅ Товар <b>{data.get('name')}</b> успешно добавлен!", parse_mode="HTML"
    )
    await state.clear()
