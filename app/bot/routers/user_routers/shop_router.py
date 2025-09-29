from aiogram import F
from app.config import settings
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.dispatcher.router import Router
from app.bot.schemas import CartItemFilterModel, CategoryFilterModel
from app.db.database import async_session_maker
from aiogram.types import Message, CallbackQuery
from app.db.dao import CategoryDAO, ProductDao, CartItemDAO
from app.bot.keyboards.inline_kb import (
    CartCallback,
    CategoryCallback,
    ProductCallback,
    ProductListCallback,
    MainMenuCallback,
    back_to_menu,
    categories_kb,
    products_kb,
    back_categories_kb,
)


shop_router = Router()


@shop_router.callback_query(MainMenuCallback.filter(F.action == "shop"))
async def category_callback(query: CallbackQuery, state: FSMContext):
    await state.clear()
    async with async_session_maker() as session:
        categories = await CategoryDAO.get_all(
            session=session, filters=CategoryFilterModel(deleted=False)
        )

    if not categories:
        await query.message.edit_text(
            text="Обновляем ассортимент! 🛠️ Скоро вернемся с новыми категориями. Спасибо, что вы с нами!",
            reply_markup=back_to_menu(),
        )
        return

    await query.message.edit_text(
        text="⚡️ Вот наши категории товаров:",
        reply_markup=categories_kb(categories=categories),
    )
    return


@shop_router.callback_query(CategoryCallback.filter(F.action == "show"))
async def show_products(callback: CallbackQuery, callback_data: CategoryCallback):
    await render_products_page(callback.message, category_id=callback_data.id, page=1)


@shop_router.callback_query(CategoryCallback.filter(F.action == "back"))
async def back_to_categories(callback: CallbackQuery):
    async with async_session_maker() as session:
        categories = await CategoryDAO.get_all(session=session)
    await callback.message.edit_text(
        "Выберите категорию:", reply_markup=categories_kb(categories)
    )
    return


@shop_router.callback_query(ProductListCallback.filter())
async def paginate_products(
    callback: CallbackQuery, callback_data: ProductListCallback
):
    await render_products_page(
        callback.message, category_id=callback_data.category_id, page=callback_data.page
    )


async def render_products_page(message: Message, category_id: int, page: int):
    async with async_session_maker() as session:
        products = await ProductDao.get_products_by_category_id(
            session=session, category_id=category_id
        )
    if not products:
        await message.delete()
        await message.answer(
            "📭 Товары в этой категории скоро появятся!\nМы активно над этим работаем. Оставайтесь на связи! 🔄"
        )
        return

    size = settings.PRODUCTS_SIZE
    total_count = len(products)
    start = (page - 1) * size
    page_products = products[start : start + size]

    await message.delete()
    await message.answer(
        f"📦 Товары в категории (стр. {page}/{(total_count + size - 1) // size}):",
        reply_markup=products_kb(
            products=page_products,
            category_id=category_id,
            page=page,
            total_count=total_count,
        ),
    )


@shop_router.callback_query(ProductCallback.filter())
async def show_product_detail(callback: CallbackQuery, callback_data: ProductCallback):
    async with async_session_maker() as session:
        product = await ProductDao.get_by_id(session, callback_data.id)

    if not product:
        await callback.answer(
            "😔 Не удалось найти этот товар\nПосмотрите другие предложения из нашего каталога! 🛍️",
            show_alert=True,
        )
        return

    async with async_session_maker() as session:
        item = await CartItemDAO.get_cart_item_by_product_id(
            product_id=callback_data.product_id,
            session=session,
            user_id=callback.message.from_user.id,
        )
    if not item:
        await callback.message.delete()
        await callback.message.answer_photo(
            product.image_path,
            caption=(
                f"<b>{product.title}</b>\n\n"
                f"{product.description}\n\n"
                f"💰 Цена: {product.price:.2f} ₽"
            ),
            parse_mode="HTML",
            reply_markup=back_categories_kb(
                product_id=product.id, category_id=product.category_id
            ),
        )
        return


@shop_router.callback_query(CartCallback.filter())
async def ask_quantity(
    callback: CallbackQuery, callback_data: CartCallback, state: FSMContext
):
    async with async_session_maker() as session:
        item = await CartItemDAO.get_cart_item_by_product_id(
            product_id=callback_data.product_id,
            session=session,
            user_id=callback.message.from_user.id,
        )
    if not item:
        async with async_session_maker() as session:
            await CartItemDAO.add(
                session=session,
                values=CartItemFilterModel(
                    user_id=callback.message.from_user.id,
                    product_id=callback_data.product_id,
                ),
            )
        await callback.answer(
            text="Продукт успешно добавлен в вашу корзину\nДля изменения количества товара перейдите в корзину"
        )

    await callback.answer(text="Данный продукт уж")
