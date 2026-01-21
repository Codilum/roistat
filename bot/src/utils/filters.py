from aiogram.filters import Filter
from aiogram.types import Message, CallbackQuery
from aiogram.filters.callback_data import CallbackData

from config import SETTINGS

class AllowedUsersFilter(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in SETTINGS.ALLOWED_USERS
    
class isText(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.text is not None

class TextFilter(Filter):
    def __init__(self, texts: list[str]):
        self.texts = texts

    async def __call__(self, message: Message) -> bool:
        return message.text in self.texts

class CallbackFilter(Filter):
    def __init__(self, callbacks: list[str]):
        self.callbacks = callbacks

    async def __call__(self, callback: CallbackQuery) -> bool:
        return callback.data in self.callbacks

class isPhoto(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.photo is not None

class isImage(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.photo is not None
    
class isContact(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.contact is not None

class MultiSelectCallbackFactory(CallbackData, prefix="multi"):
    """Фабрика callback-данных для множественного выбора."""
    action: str 
    key: str 
