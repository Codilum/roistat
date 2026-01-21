from config import settings
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums.parse_mode import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage


botSettings = DefaultBotProperties(
    parse_mode=ParseMode.HTML,
)

bot = Bot(token=settings.botToken, default=botSettings)
dp = Dispatcher(storage=MemoryStorage())
