from aiogram import types
from typing import Literal
from app.config import settings
from app.db.models import Category, Product
from aiogram.filters.callback_data import CallbackData
from aiogram.utils.keyboard import InlineKeyboardBuilder


# Кнопка возвращения на главную страницу
class BackToMenuCallback(CallbackData, prefix="back_menu"):
    pass


def back_to_menu() -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🏠 Главное меню",
        callback_data=BackToMenuCallback().pack(),
    )
    return builder.as_markup()


# Кнопки на главной странице
class MainMenuCallback(CallbackData, prefix="menu"):
    action: str


def main_menu_kb(is_admin: bool) -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🛒 Корзина",
        callback_data=MainMenuCallback(action="basket").pack(),
    )
    builder.button(
        text="📦 Мои заказы",
        callback_data=MainMenuCallback(action="orders").pack(),
    )
    builder.button(
        text="🏪 Магазин",
        callback_data=MainMenuCallback(action="shop").pack(),
    )
    if is_admin:
        builder.button(
            text="⚙️ Администрирование",
            callback_data=MainMenuCallback(action="admin_panel").pack(),
        )
    builder.adjust(1)
    return builder.as_markup()


def back_to_admin_menu() -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⬅️ Назад",
        callback_data=MainMenuCallback(action="admin_panel").pack(),
    )
    return builder.as_markup()


# Кнопки для действий администратора
class AdministrationMenuCallback(CallbackData, prefix="admin_menu"):
    action: str


def admin_menu_kb() -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📋 Список заказов",
        callback_data=AdministrationMenuCallback(action="order_list").pack(),
    )
    builder.button(
        text="🔄 Изменение статуса заказа",
        callback_data=AdministrationMenuCallback(action="change_status").pack(),
    )
    builder.button(
        text="📁 Добавление категории",
        callback_data=AdministrationMenuCallback(action="add_category").pack(),
    )
    builder.button(
        text="➕ Добавление товара",
        callback_data=AdministrationMenuCallback(action="add_product").pack(),
    )
    builder.button(
        text="✏️ Редактирование категорий",
        callback_data=AdministrationMenuCallback(action="edit_categories").pack(),
    )
    builder.button(
        text="🎛️ Редактирование товаров",
        callback_data=AdministrationMenuCallback(action="edit_products").pack(),
    )
    builder.button(
        text="🏠 Главное меню",
        callback_data=BackToMenuCallback().pack(),
    )
    builder.adjust(1)
    return builder.as_markup()


class ProductCallback(CallbackData, prefix="prod"):
    id: int


class CategoryCallback(CallbackData, prefix="cat"):
    id: int
    action: Literal["show", "back"]


class ProductListCallback(CallbackData, prefix="plist"):
    category_id: int
    page: int


class CartCallback(CallbackData, prefix="cart"):
    product_id: int


def categories_kb(
        categories: list[Category],
        changed: bool = False
    ) -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=category.name,
            callback_data=CategoryCallback(id=category.id, action="show").pack(),
        )
    if changed:
        builder.button(
        text="⬅️ Назад",
        callback_data=MainMenuCallback(action="admin_panel").pack(),
        )
    else:
        builder.button(
        text="🏠 Главное меню",
        callback_data=BackToMenuCallback().pack(),
        )
    builder.adjust(2, 1)
    return builder.as_markup()


def products_kb(
    products: list[Product], category_id: int, page: int, total_count: int
) -> types.InlineKeyboardMarkup:
    size = settings.PRODUCTS_SIZE
    builder = InlineKeyboardBuilder()

    for prod in products:
        builder.button(
            text=prod.title,
            callback_data=ProductCallback(id=prod.id).pack(),
        )

    nav_row = []
    # Если необходима кнопка назад
    if page > 1:
        nav_row.append(
            types.InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=ProductListCallback(
                    category_id=category_id, page=page - 1
                ).pack(),
            )
        )

    # Если необходима кнопка вперед
    if page * size < total_count:
        nav_row.append(
            types.InlineKeyboardButton(
                text="Вперёд ➡️",
                callback_data=ProductListCallback(
                    category_id=category_id, page=page + 1
                ).pack(),
            )
        )

    if nav_row:
        builder.row(*nav_row)

    builder.row(
        types.InlineKeyboardButton(
            text="📂 Категории",
            callback_data=CategoryCallback(id=0, action="back").pack(),
        )
    )

    builder.adjust(1)
    return builder.as_markup()


def back_categories_kb(product_id: int, category_id: int) -> types.InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🛒 Добавить в корзину",
        callback_data=CartCallback(product_id=product_id).pack(),
    )
    builder.button(
        text="⬅️ Назад к товарам",
        callback_data=CategoryCallback(id=category_id, action="show").pack(),
    )
    return builder.as_markup()
