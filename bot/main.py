import asyncio
import sys
import os

# Добавляем корень проекта в путь поиска модулей, чтобы можно было импортировать api
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from bot import bot, dp
from src.handlers import commands, messagaes
from api.src.amoCrm.run import init_amocrm


def include_routers() -> None:
    """
    Включает все необходимые роутеры.
    """
    dp.include_routers(
        commands.router,
        messagaes.router,
    )


async def run_bot() -> None:
    """
    Асинхронная функция для запуска бота:
    - Удаляет предыдущий webhook с игнорированием ожидающих обновлений.
    - Запускает polling.
    """
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


async def main():
    init_amocrm()
    include_routers()
    await run_bot()


if __name__ == "__main__":
    asyncio.run(main())
