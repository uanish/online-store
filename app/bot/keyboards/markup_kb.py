from typing import Dict
from app.db.models import User
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup, ReplyKeyboardRemove


del_kbd = ReplyKeyboardRemove()


to_admin_panel_text_dict = {
    "to_admin_panel": "⬅️ Назад",
}


def request_contact_kb():
    kb = ReplyKeyboardBuilder()
    kb.button(text=to_admin_panel_text_dict.get("to_admin_panel"))
    return kb.as_markup(resize_keyboard=True)
