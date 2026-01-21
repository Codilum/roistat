from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

ASK_BUTTONS = ["Интернет-магазин", "Отделка парной"]
PHONE_BUTTON = "Поделиться контактом"

removeReply = ReplyKeyboardRemove()

async def ask_kb() -> ReplyKeyboardMarkup:
    """Главное меню."""
    builder = ReplyKeyboardBuilder()
    for text in ASK_BUTTONS:
        builder.add(KeyboardButton(text=text))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=False)


async def phone_kb() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены."""
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text=PHONE_BUTTON, request_contact=True))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)
